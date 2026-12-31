"""Optional interactive replication. Ordinary delivery. No login or message automation.

A portable CDP implementation of the selection used for the published excerpts.
Only allowlisted values and run-local aliases reach stdout. Diagnostics go to stderr.
"""
import argparse
import asyncio
import base64
from collections import Counter
import json
import re
import struct
import sys
from urllib.parse import parse_qs, urlsplit

from analyzer import _body

REG = "https://chatgpt.com/ces/v1/rgstr"
INTAKE = "https://chatgpt.com/ces/v1/telemetry/intake"
PRODUCT = "https://claude.ai/api/event_logging/v2/batch"
RUM = "https://claude.ai/api/v2/rum"
PIXEL = "https://s-cdn.anthropic.com/images/<number>.gif"
PAGES = {"https://claude.ai/new", "https://claude.ai/new?incognito",
         "https://claude.ai/new?incognito=true"}
PREFIX = "openai.buf.dev/openai/protobuf-analytics-events/protobuf_analytics_events.v1."
FINISH = PREFIX + "ChatgptTurnFinish"
EXCHANGE = PREFIX + "ChatgptConversationTurnTurnExchangeComplete"
SEND, CREATE = "claudeai.message.sent", "chorus.conversation_created"
# Fail closed on unfamiliar keys. Silently dropping a new property would undermine
# the comparison between the creation event and the send event.
KNOWN = set("""
account_uuid organization_uuid billing_type surface incognito_mode version message_index
seconds_since_last_message model model_surface client_platform org_type has_attachments
has_files has_sync_sources is_negative is_keep_going is_new_conversation has_personalized_style
include_profile_preferences is_incognito is_yukon_gold artifact_pane composer_place
screenshot_file_count text_formatting message_length multiple_newline_count
single_newline_count send_origin chat_backend _dual_fire anonymous_id service_name path
conversation_uuid source has_project
""".split())


def require(ok):
    if not ok:
        raise ValueError("unrecognized field or missing value")


def unpack(request):
    chunks = request.get("postDataEntries")
    if chunks:
        raw = b"".join(base64.b64decode(item["bytes"], validate=True) for item in chunks)
    else:
        raw = request["postData"].encode()
    rows = _body({"postData": {"encoding": "base64", "text": base64.b64encode(raw).decode()}})
    fmt = "gzip" if raw.startswith(b"\x1f\x8b") else "zlib" if raw.startswith(b"x") else "json"
    return fmt, len(raw), rows


class Projection:
    def __init__(self):
        self.labels = {}
        self.counts = Counter()

    def alias(self, kind, value):
        require(isinstance(value, str) and len(value.strip()) >= 5)
        if kind == "email":
            require("@" in value)
        key = (kind, value)
        if key not in self.labels:
            self.counts[kind] += 1
            self.labels[key] = f"{kind}{self.counts[kind]}"
        return self.labels[key]

    def select(self, obj, spec):
        out = {}
        for field, rule in spec.items():
            value = obj[field]
            if isinstance(rule, dict):
                out[field] = self.select(value, rule)
            elif rule is bool:
                require(type(value) is bool)
                out[field] = value
            elif rule is float:
                require(type(value) in (float, int) and 0 <= value < 1_000_000)
                out[field] = value
            elif isinstance(rule, set):
                require(value in rule)
                out[field] = value
            else:
                out[field] = self.alias(rule, value)
        return out

    def image(self, query):
        q = parse_qs(query, keep_blank_values=True)
        require(all(len(q[k]) == 1 for k in ("ui", "u", "t")))
        require(q["u"][0] in PAGES and q["t"] == ["Claude"])
        return {"ui": self.alias("cu", q["ui"][0]), "u": q["u"][0], "t": "Claude"}

    def project(self, route, event):
        if route == REG:
            params = event.get("metadata", {}).get("eventParams", {})
            name = params.get("@type")
            if name == FINISH:
                fields = {"userMessageMetadata": {"id": "gm", "conversation":
                          {"id": "gc", "isTemporary": bool}}}
            elif name == EXCHANGE:
                fields = {"conversationId": "gc", "turnId": "gm", "requestId": "gr",
                          "turnTraceId": "gt", "serverMetadata": {"messageId": "gm",
                          "requestId": "gr", "turnTraceId": "gt"}, "firstInputToSendMs": float}
            else:
                return
            return self.select(event, {"eventName": {"__protobuf_structured_event__"},
                "user": {"userID": "gu", "email": "email"},
                "metadata": {"eventParams": {"@type": {FINISH, EXCHANGE}, **fields}}})
        if route == INTAKE and event.get("turn_analytics", {}).get("temporary_chat") is True:
            return self.select(event, {"usr": {"user_id": "gu"}, "turn_analytics": {
                "temporary_chat": bool, "conversation_id": "gc", "server_request_id": "gr",
                "turn_trace_id": "gt", "server_ste_metadata": {"message_id": "gm"},
                "time_since_prompt_sent_ms": float, "first_input_to_send_ms": float}})
        if route == RUM and event.get("usr", {}).get("id"):
            fields = {"usr": {"id": "cu", "organization_id": "co"}}
            if event.get("action", {}).get("target", {}).get("name") == "chat.time_to_first_token":
                fields.update(action={"target": {"name": {"chat.time_to_first_token"}}},
                              context={"chat.is_incognito": bool, "chat.conversation_uuid": "cc",
                                       "chat.message_index": float, "chat.is_new_conversation": bool,
                                       "duration_ms": float})
            return self.select(event, fields)
        if route == PRODUCT:
            data = event.get("event_data", {})
            name = data.get("event_name")
            if name not in (SEND, CREATE):
                return
            ids = {"account_uuid": "cu", "organization_uuid": "co"}
            out = self.select(event, {"event_type": {"ProductAnalyticsEvent"},
                              "event_data": {"event_name": {SEND, CREATE}, **ids}})
            props = json.loads(data["properties"])
            require(isinstance(props, dict) and props.keys() <= KNOWN)
            fields = {**ids, "incognito_mode": bool}
            if name == SEND:
                fields.update(org_type={"claude_team"}, is_incognito=bool, message_length=float,
                              message_index=float, is_new_conversation=bool)
            if name == CREATE or "conversation_uuid" in props:
                fields["conversation_uuid"] = "cc"
            out["event_data"]["properties"] = self.select(props, fields)
            out["property_keys"] = list(props)
            return out


class Recorder:
    def __init__(self, service):
        self.service = service
        self.projection = Projection()
        self.pending = {}
        self.skipped = 0
        self.cache = set()

    def request(self, p):
        key = p["requestId"]
        self.pending.pop(key, None)
        try:
            req = p["request"]
            url = urlsplit(req["url"])
            route = f"{url.scheme}://{url.netloc}{url.path}"
            pixel = re.fullmatch(r"https://s-cdn\.anthropic\.com/images/[0-9]+\.gif", route)
            routes = (REG, INTAKE) if self.service == "chatgpt" else (RUM, PRODUCT)
            if pixel and req["method"] == "GET" and self.service == "claude":
                item = {"method": "GET", "url": PIXEL, "query": self.projection.image(url.query)}
            elif route in routes and req["method"] == "POST":
                fmt, size, rows = unpack(req)
                hits = []
                for i, row in enumerate(rows):
                    try:
                        hit = self.projection.project(route, row)
                    except (ValueError, KeyError, TypeError, AttributeError):
                        self.skipped += 1
                        continue
                    if hit:
                        hits.append([i, hit])
                if not hits:
                    return
                item = {"method": "POST", "url": route, "encoding": fmt, "bytes": size,
                        "count": len(rows), "selected": hits}
            else:
                return
            load = self.projection.alias("load", p["loaderId"])
            self.pending[key] = {"load": load, **item, "response": {"end": "pending"}}
        except Exception:
            # A parse error may contain sensitive input. Never log the exception.
            self.skipped += 1

    def response(self, p):
        key = p["requestId"]
        if key not in self.pending:
            return
        r = p["response"]
        out = self.pending[key]["response"]
        out.update(status=int(r["status"]), remote=bool(r.get("remoteIPAddress")),
                   cache=key in self.cache or any(r.get(k) for k in
                         ("fromDiskCache", "fromServiceWorker", "fromPrefetchCache")))
        if r.get("mimeType") == "image/gif":
            out["mime"] = "image/gif"

    def finish(self, p, failed=False):
        item = self.pending.get(p["requestId"])
        if item:
            item["response"]["end"] = "failed" if failed else "finished"
            if "encodedDataLength" in p:
                item["response"]["transfer"] = int(p["encodedDataLength"])

    async def results(self, session):
        output = []
        refs = set()
        for key, row in self.pending.items():
            if row["url"] == RUM:
                selected = []
                for i, hit in row["selected"]:
                    ref = (row["load"], hit["usr"]["id"])
                    if "action" in hit or (ref not in refs and row["response"].get("status") == 202
                                           and row["response"]["end"] == "finished"):
                        selected.append([i, hit])
                        refs.add(ref)
                if not selected:
                    continue
                row = {**row, "selected": selected}
            if row["url"] == PIXEL and row["response"]["end"] == "finished":
                try:
                    body = await session.send("Network.getResponseBody", {"requestId": key})
                    raw = base64.b64decode(body["body"], validate=True)
                    require(body["base64Encoded"] and raw[:6] in (b"GIF87a", b"GIF89a"))
                    row["response"]["gif"] = [len(raw), *struct.unpack("<HH", raw[6:10])]
                except Exception:
                    self.skipped += 1
            output.append(row)
        return output


async def run(service):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=False)
        try:
            page = await browser.new_page()
            await page.goto("https://claude.ai/new" if service == "claude" else "https://chatgpt.com/")
            print("Sign in manually to a dedicated test account and open a blank composer. "
                  "Press Enter here to start.", file=sys.stderr)
            await asyncio.to_thread(input)
            session = await page.context.new_cdp_session(page)
            recorder = Recorder(service)
            session.on("Network.requestWillBeSent", recorder.request)
            session.on("Network.responseReceived", recorder.response)
            session.on("Network.requestServedFromCache", lambda p: recorder.cache.add(p["requestId"]))
            session.on("Network.loadingFinished", recorder.finish)
            session.on("Network.loadingFailed", lambda p: recorder.finish(p, True))
            await session.send("Network.enable", {"maxPostDataSize": 2_000_000,
                               "maxResourceBufferSize": 5_000_000, "maxTotalBufferSize": 50_000_000})
            print("Ordinary delivery enabled. Follow the request guide in this tab only. "
                  "Press Enter once the final batches have flushed.", file=sys.stderr)
            await asyncio.to_thread(input)
            output = await recorder.results(session)
            print(json.dumps({"skipped": recorder.skipped, "requests": output}, indent=2))
        finally:
            await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("service", choices=["claude", "chatgpt"])
    args = parser.parse_args()
    try:
        asyncio.run(run(args.service))
    except ImportError:
        sys.exit("Install Playwright and Chromium in a dedicated environment first.")
    except Exception:
        sys.exit("Capture incomplete. Check browser setup or repeat with DevTools.")
