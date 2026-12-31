"""Replay selected, already pseudonymized fields and test unsafe inputs offline."""
import asyncio
import base64
import copy
import gzip
import json
from pathlib import Path
import unittest
import zlib

from capture import PIXEL, PRODUCT, REG, RUM, Projection, Recorder

BASE = Path(__file__).resolve().parents[1]
DATA = json.loads((BASE / "evidence/requests/excerpts.json").read_text())


class Replay(unittest.TestCase):
    def test_fields_round_trip(self):
        # Rehydrate placeholders only. No attempt to reconstruct deleted content.
        projection = Projection()
        for batch in DATA:
            for _, raw in batch.get("selected", []):
                def substitute(x):
                    if isinstance(x, dict):
                        return {k: substitute(v) for k, v in x.items()}
                    if x == "email1":
                        return "synthetic@example.test"
                    if isinstance(x, str) and x.startswith(("gu", "gm", "gr", "gt", "gc", "cu", "co", "cc")) and x[-1:].isdigit():
                        return "fixture-" + x
                    return x
                event = substitute(raw)
                if batch["url"] == PRODUCT:
                    data = event["event_data"]
                    props = data["properties"]
                    data["properties"] = json.dumps({k: props.get(k, "omitted") for k in event.pop("property_keys")})
                self.assertEqual(projection.project(batch["url"], event), raw)

    def test_no_arbitrary_output(self):
        recorder = Recorder("chatgpt")
        item = copy.deepcopy(DATA[-1]["selected"][1][1])
        item["user"]["email"] = "never-share@example.test"
        item["user"]["userID"] = "never-share-user"
        msg = item["metadata"]["eventParams"]["userMessageMetadata"]
        msg.update(id="never-share-msg", content="never-share-text")
        msg["conversation"]["id"] = "never-share-chat"
        raw = gzip.compress(json.dumps({"events": [item]}).encode())
        recorder.request({"loaderId": "never-share-load", "requestId": "never-share-request",
            "request": {"url": REG + "?tracking=never-share-query", "method": "POST",
            "headers": {"Cookie": "never-share-cookie"},
            "postDataEntries": [{"bytes": base64.b64encode(raw).decode()}]}})
        recorder.response({"requestId": "never-share-request",
            "response": {"status": 202, "remoteIPAddress": "never-share-ip"}})
        recorder.finish({"requestId": "never-share-request"}, True)
        out = asyncio.run(recorder.results(None))
        self.assertEqual(out[0]["response"]["end"], "failed")
        self.assertEqual(out[0]["response"]["status"], 202)
        self.assertNotIn("never-share", json.dumps(out))

    def test_changed_schema(self):
        event = copy.deepcopy(DATA[5]["selected"][0][1])
        data = event["event_data"]
        data.update(account_uuid="account-X", organization_uuid="organization-X")
        props = data["properties"]
        props.update(account_uuid="account-X", organization_uuid="organization-X",
                     conversation_uuid="conversation-X")
        data["properties"] = json.dumps(props)
        result = Projection().project(PRODUCT, event)
        self.assertIn("conversation_uuid", result["property_keys"])
        self.assertEqual(result["event_data"]["properties"]["conversation_uuid"], "cc1")
        data["properties"] = json.dumps({**props, "unknown_sensitive_key": True})
        with self.assertRaises(ValueError):
            Projection().project(PRODUCT, event)

    def test_same_load_and_cache(self):
        class Session:
            async def send(self, method, args):
                return {"base64Encoded": True, "body": "R0lGODlhAQABAA=="}
        rec = Recorder("claude")
        for lid in ("normal", "private"):
            url = PIXEL.replace("<number>", "224") + "?ui=opaque-user&t=Claude&u=https://claude.ai/new"
            if lid == "private":
                url += "%3Fincognito%3Dtrue"
            rec.request({"loaderId": lid, "requestId": lid, "request": {"url": url, "method": "GET"}})
            rec.cache.add(lid)
            rec.response({"requestId": lid, "response": {"status": 200, "mimeType": "image/gif"}})
            rec.finish({"requestId": lid, "encodedDataLength": 0})
            row = {"usr": {"id": "opaque-user", "organization_id": "workplace"}}
            body = base64.b64encode(zlib.compress(json.dumps(row).encode())).decode()
            rec.request({"loaderId": lid, "requestId": "ref"+lid, "request": {"url": RUM,
                         "method": "POST", "postDataEntries": [{"bytes": body}]}})
            rec.response({"requestId": "ref"+lid, "response": {"status": 202}})
            rec.finish({"requestId": "ref"+lid})
        a, b, c, d = asyncio.run(rec.results(Session()))
        self.assertNotEqual(a["load"], c["load"])
        self.assertEqual([a["load"], c["load"]], [b["load"], d["load"]])
        self.assertEqual(a["query"]["ui"], b["selected"][0][1]["usr"]["id"])
        self.assertTrue(c["response"]["cache"])
        self.assertEqual(c["response"]["gif"], [10, 1, 1])

    def test_bad_inputs(self):
        rec = Recorder("claude")
        for url in ("https://unrelated.example/images/1.gif", PIXEL.replace("<number>", "124") +
                    "?ui=first&ui=second&u=https://claude.ai/new&t=Claude"):
            rec.request({"loaderId": "loader", "requestId": "x",
                         "request": {"url": url, "method": "GET"}})
        self.assertEqual(rec.skipped, 1)
        self.assertEqual(rec.pending, {})


if __name__ == "__main__":
    unittest.main()
