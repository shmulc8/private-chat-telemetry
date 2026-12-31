"""Offline, redaction-first analysis of a user's own synthetic HAR capture.

The analyzer never prints URLs, identifiers, email addresses or event bodies.  It
accepts a HAR file and returns counts, exact-match counts and coarse request
outcomes.  It makes no network requests.
"""

from __future__ import annotations

import argparse
import base64
import json
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import zlib

MAX_BODY_BYTES = 16 * 1024 * 1024
SIFT_HOSTS = {"s-cdn.anthropic.com", "b-0.hexagon-cdn.com", "hexagon-analytics.com"}
DATADOG_HOSTS = {
    "browser-intake-datadoghq.com",
    "browser-intake-us5-datadoghq.com",
    "browser-intake-datadoghq.eu",
    "browser-intake-us5-datadoghq.eu",
    "browser-intake-ddog-gov.com",
}


def _field(value, path):
    if isinstance(value, dict) and path in value:
        return value[path]
    # Event payloads commonly use dotted field names, for example
    # {"chat.is_incognito": true}. Prefer the longest dotted prefix.
    if isinstance(value, dict):
        parts = path.split(".")
        for cut in range(len(parts) - 1, 0, -1):
            prefix = ".".join(parts[:cut])
            if prefix in value:
                return _field(value[prefix], ".".join(parts[cut:]))
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def _bounded_decompress(data):
    decoder = zlib.decompressobj(47)
    result = decoder.decompress(data, MAX_BODY_BYTES + 1)
    if len(result) > MAX_BODY_BYTES or not decoder.eof or decoder.unused_data:
        raise ValueError("body exceeds decode bound")
    return result


def _body(request):
    post = request.get("postData") or {}
    text = post.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("missing body")
    if len(text.encode()) > MAX_BODY_BYTES * 2:
        raise ValueError("encoded body exceeds decode bound")
    data = text.encode()
    if post.get("encoding") == "base64" or post.get("_encoding") == "base64":
        data = base64.b64decode(data, validate=True)
    if data.startswith(b"\x1f\x8b") or data[:2] in (b"x\x01", b"x^", b"x\x9c", b"x\xda"):
        data = _bounded_decompress(data)
    if len(data) > MAX_BODY_BYTES:
        raise ValueError("body exceeds decode bound")
    text = data.decode("utf-8")
    try:
        values = [json.loads(text)]
    except json.JSONDecodeError:
        values = [json.loads(row) for row in text.splitlines() if row.strip()]
    rows = []
    for value in values:
        if isinstance(value, dict) and isinstance(value.get("events"), list):
            value = value["events"]
        rows.extend(value if isinstance(value, list) else [value])
    if not all(isinstance(row, dict) for row in rows):
        raise ValueError("body is not an event object or list")
    return rows


def _real_identifier(value):
    if not isinstance(value, str) or len(value.strip()) < 8:
        return False
    lowered = value.lower()
    return not any(
        word in lowered
        for word in (
            "redacted",
            "removed",
            "masked",
            "placeholder",
            "fake",
            "test",
            "example",
            "[hidden]",
            "***",
        )
    )


def _complete(values):
    return all(_real_identifier(value) for value in values)


def _email(value):
    return isinstance(value, str) and "@" in value and "." in value.rsplit("@", 1)[-1]


def _outcome(entry):
    """Return a coarse transport outcome without exposing response details."""
    response = entry.get("response") or {}
    status = response.get("status")
    failed = entry.get("_error") or entry.get("error") or response.get("_error")
    blocked = entry.get("_blockedReason") or response.get("_blockedReason")
    if (
        isinstance(status, int)
        and 200 <= status < 300
        and failed
        and "abort" in str(failed).lower()
    ):
        return "http_2xx_then_aborted"
    if failed or blocked:
        return "blocked" if blocked or "block" in str(failed).lower() else "failed"
    if not isinstance(status, int) or not 100 <= status <= 599:
        return "unknown"
    return "http_2xx" if 200 <= status < 300 else "http_response"


def _is_direct(host, path):
    return host in DATADOG_HOSTS and path in ("/api/v2/rum", "/api/v2/logs")


def _single_query(query, name):
    """Return one unambiguous query value, or None when absent/duplicated."""
    values = query.get(name)
    return values[0] if isinstance(values, list) and len(values) == 1 else None


def _sift_incognito_flag(beacon_url):
    """Classify the page URL encoded in a Sift image.

    A bare ``?incognito`` and the current ``?incognito=true`` form are both
    accepted. Explicit false, repeated values and other values are unknown.
    """
    try:
        page = urlsplit(beacon_url)
        if (
            page.scheme != "https"
            or page.username is not None
            or page.hostname != "claude.ai"
            or page.port not in (None, 443)
            or page.path != "/new"
        ):
            return None
        query = parse_qs(page.query, keep_blank_values=True)
        values = query.get("incognito")
        if values is None:
            return False
        if len(values) != 1 or values[0].lower() not in ("", "true"):
            return None
        return True
    except ValueError:
        return None


def _successful_gif(entry):
    response = entry.get("response") or {}
    if response.get("status") != 200 or _outcome(entry) != "http_2xx":
        return False
    if (entry.get("_fromCache") or entry.get("_servedFromCache")
            or response.get("_fromCache") or response.get("_fromDiskCache")
            or response.get("_fromServiceWorker") or response.get("_fromPrefetchCache")
            or response.get("_transferSize") == 0 or response.get("redirectURL")):
        return False
    content = response.get("content") or {}
    mime = content.get("mimeType") or response.get("mimeType") or ""
    return str(mime).split(";", 1)[0].strip().lower() == "image/gif"


def _private_reference(service, event):
    if service == "ChatGPT":
        meta = _field(event, "metadata.eventParams.userMessageMetadata")
        conversation = _field(meta, "conversation")
        if isinstance(conversation, dict) and conversation.get("isTemporary") is True:
            return (
                "ChatGPT",
                _field(event, "user.userID"),
                conversation.get("id"),
                _field(meta, "id"),
            )
    if _field(event, "event_data.event_name") == "chorus.conversation_created":
        props = _field(event, "event_data.properties")
        if isinstance(props, str):
            try:
                props = json.loads(props)
            except json.JSONDecodeError:
                return None
        if isinstance(props, dict) and props.get("incognito_mode") is True:
            return (
                "Claude",
                props.get("account_uuid"),
                props.get("conversation_uuid"),
                props.get("organization_uuid"),
            )
    return None


def _candidate(event):
    if _field(event, "turn_analytics.temporary_chat") is True:
        yield (
            "ChatGPT",
            _field(event, "usr.user_id"),
            _field(event, "turn_analytics.conversation_id"),
            _field(event, "turn_analytics.server_ste_metadata.message_id"),
        )
    if any(_field(event, k) is True for k in ("context.is_incognito", "context.chat.is_incognito")):
        yield (
            "Claude",
            _field(event, "usr.id"),
            _field(event, "context.conversation_uuid")
            or _field(event, "context.chat.conversation_uuid"),
            _field(event, "usr.organization_id"),
        )


def analyze_har(har):
    """Return only aggregate, redacted findings from a HAR dictionary."""
    entries = har["log"]["entries"]
    if not isinstance(entries, list):
        raise ValueError("Missing entries")
    stats = Counter(
        chatgpt_email_both_ids_temporary_records=0,
        chatgpt_temporary_skip_upstream_false=0,
        unreadable_relevant_bodies=0,
    )
    refs = set()
    candidates = []
    rum_user_ids = set()
    successful_rum_user_ids = set()
    sift_rows = []
    sift_accepted = {}
    sift = Counter()
    sift["incognito_url_fields"] = 0
    sift_modes = Counter()
    malformed = 0

    for entry in entries:
        request = entry.get("request") or {}
        if not request.get("url"):
            continue
        try:
            url = urlsplit(request.get("url", ""))
            host, path = (url.hostname or "").lower(), url.path
            if url.scheme != "https" or url.port not in (None, 443):
                continue
        except ValueError:
            malformed += 1
            continue
        outcome = _outcome(entry)
        if (
            request.get("method") == "GET"
            and host in SIFT_HOSTS
            and path.startswith("/images/")
            and path.endswith(".gif")
        ):
            query = parse_qs(url.query, keep_blank_values=True)
            sift["beacon_attempts"] += 1
            sift["beacon_" + outcome] += 1
            if "t" in query:
                sift["title_fields"] += 1
            if "ui" in query or "uu" in query or "S" in query:
                sift["identity_fields"] += 1
            beacon_url = _single_query(query, "u") or ""
            flag = _sift_incognito_flag(beacon_url)
            if flag:
                sift["incognito_url_fields"] += 1
            sift_modes[
                "incognito"
                if flag is True
                else "standard_or_unknown"
                if flag is False
                else "unknown"
            ] += 1
            ui = _single_query(query, "ui")
            title = _single_query(query, "t")
            request_key = request.get("url")
            sift_rows.append((ui, title, flag))
            if flag is True and ui and _successful_gif(entry):
                sift_accepted[request_key] = ui
            continue
        if request.get("method") != "POST":
            continue
        is_proxy = (host, path) in {
            ("chatgpt.com", "/ces/v1/telemetry/intake"),
            ("claude.ai", "/api/v2/rum"),
        }
        app = {
            ("chatgpt.com", "/ces/v1/rgstr"): "ChatGPT",
            ("claude.ai", "/api/event_logging/v2/batch"): "Claude",
        }.get((host, path))
        direct = _is_direct(host, path)
        if not is_proxy and not app and not direct:
            continue
        key = (
            "direct_intake"
            if direct
            else "first_party_monitoring"
            if is_proxy
            else "product_or_registration"
        )
        stats[key + "_posts"] += 1
        stats[key + "_" + outcome] += 1
        try:
            rows = _body(request)
        except (ValueError, TypeError, KeyError, OSError, zlib.error):
            malformed += 1
            stats["unreadable_relevant_bodies"] += 1
            continue
        for event in rows:
            if app:
                ref = _private_reference(app, event)
                if ref and _complete(ref[1:]):
                    refs.add(ref)
                    if app == "ChatGPT" and _email(_field(event, "user.email")):
                        stats["chatgpt_email_both_ids_temporary_records"] += 1
                continue
            if (
                host == "chatgpt.com"
                and _field(event, "turn_analytics.temporary_chat") is True
                and _field(event, "oai.skip_upstream") is False
            ):
                stats["chatgpt_temporary_skip_upstream_false"] += 1
            user_id = _field(event, "usr.id")
            if host == "claude.ai" and _real_identifier(user_id):
                rum_user_ids.add(user_id)
                if is_proxy and outcome == "http_2xx":
                    successful_rum_user_ids.add(user_id)
            for candidate in _candidate(event):
                if _complete(candidate[1:]) and (
                    direct or (candidate[0] == "Claude") == (host == "claude.ai")
                ):
                    candidates.append((candidate, key, outcome))

    for service in ("ChatGPT", "Claude"):
        stats[service.lower() + "_distinct_private_references"] = sum(
            1 for ref in refs if ref[0] == service
        )
        service_name = service.lower()
        stats[service_name + "_monitoring_candidates"] = sum(
            1 for candidate, _, _ in candidates if candidate[0] == service
        )
        for route in ("first_party_monitoring", "direct_intake"):
            for outcome in (
                "blocked",
                "failed",
                "unknown",
                "http_2xx",
                "http_2xx_then_aborted",
                "http_response",
            ):
                stats[f"{service_name}_{route}_exact_matches_{outcome}"] = sum(
                    1
                    for candidate, source, result in candidates
                    if candidate[0] == service
                    and source == route
                    and result == outcome
                    and candidate in refs
                )
    stats["claude_rum_user_org_conversation_private"] = sum(
        1
        for candidate, source, _ in candidates
        if candidate[0] == "Claude" and source == "first_party_monitoring"
    )
    stats["sift_ui_matching_rum_usr_id"] = sum(
        1 for ui, _, _ in sift_rows if ui in rum_user_ids and ui is not None
    )
    stats["sift_generic_title_claude"] = sum(1 for _, title, _ in sift_rows if title == "Claude")
    stats["sift_incognito_with_matching_rum_user"] = sum(
        1 for ui, _, flag in sift_rows if flag is True and ui in rum_user_ids
    )
    stats["sift_incognito_ui_matching_rum_usr_id_http_200_gif"] = sum(
        1
        for ui in sift_accepted.values()
        if ui in successful_rum_user_ids
    )
    stats["malformed_relevant_entries"] = malformed
    stats.update({"sift_" + key: value for key, value in sift.items()})
    stats.update({"sift_mode_" + key: value for key, value in sift_modes.items()})
    return dict(sorted(stats.items()))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("har", type=Path, help="a local HAR from your own synthetic test")
    args = parser.parse_args(argv)
    try:
        result = analyze_har(json.loads(args.har.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, zlib.error):
        parser.error("Could not read this HAR. No conclusion.")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
