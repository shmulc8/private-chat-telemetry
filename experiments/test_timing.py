import json
import unittest

from extract_timing import extract
from score_timing import load, reconstruct, score, transport


class Validation(unittest.TestCase):
    def setUp(self):
        self.records = load("prospective-monitoring.csv")
        self.actions = load("prospective-clicks.csv")

    def check(self):
        return score(reconstruct(self.records), self.actions, 4)

    def test_predictions(self):
        self.records.reverse()
        result = self.check()
        for item in result.values():
            self.assertTrue(item["passed"])
            self.assertEqual(item["groups"], [1, 2, 2, 1])
        self.assertEqual(result["Claude"]["errors"], [76, 64.4, 47.1, 49.7])
        self.assertEqual(result["ChatGPT"]["errors"], [53.6, 45.3, 58.1, 38])
        self.assertTrue(transport(self.records))

    def test_no_substitution(self):
        self.records.pop()
        self.assertFalse(self.check()["Claude"]["passed"])

    def test_wrong_group(self):
        self.records[0]["conversation"] = "other"
        self.assertFalse(self.check()["ChatGPT"]["passed"])

    def test_late(self):
        self.records[0]["date_ms"] = "25500"
        self.assertFalse(self.check()["ChatGPT"]["passed"])

    def test_transport_is_separate(self):
        self.records[0]["http"] = "0"
        self.assertFalse(transport(self.records))
        self.assertTrue(self.check()["ChatGPT"]["passed"])

    def test_cross_checks(self):
        joins = load("prospective-chatgpt.csv")
        extra = load("prospective-claude.csv")
        self.assertEqual([r["message_index"] for r in extra], ["0", "0", "1", "1"])
        self.assertEqual([r["new_conversation"] for r in extra], ["true", "true", "false", "false"])
        self.assertEqual([r["turn_id"] == r["server_message_id"] for r in joins],
                         [True, True, False, False])
        for r in joins + load("exchange.csv"):
            self.assertEqual(r["server_message_id"], r["diagnostic_server_message_id"])
            for k in ("trace_equal", "request_equal", "diagnostic_duration_equal"):
                self.assertEqual(r[k], "true")
        for r in extra + joins:
            self.assertEqual(1, sum(t["conversation"] == r["conversation"] and
                                    t["date_ms"] == r["date_ms"] for t in self.records))
        self.assertEqual(len({r["email"] for r in joins}), 1)
        self.assertEqual(len(extra + joins), 8)
        self.assertEqual(len(load("primary.csv")), 6)
        controls = load("draft-windows.csv")
        self.assertEqual(sum(int(r["turn_events"]) for r in controls), 0)
        self.assertEqual([r["keydown_count"] for r in load("draft-records.csv")],
                         ["54", "17", "17", "71", "17", ""])
        self.assertTrue(all(r["truncated"] == "false" and r["missing_bodies"] == "0"
                            for r in load("coverage.csv")))


class LocalCapture(unittest.TestCase):
    def test_two_services_and_redaction(self):
        def entry(url, row):
            return dict(request=dict(method="POST", url=url, postData=dict(text=json.dumps(row))),
                        response=dict(status=202))
        claude = dict(date=1234567111, action={"target": {"name": "chat.time_to_first_token"}},
                      usr=dict(id="account-987", organization_id="workplace-999"),
                      context={"chat.is_incognito": True, "duration_ms": 111,
                               "chat.conversation_uuid": "conversation-871"})
        gpt = dict(date=1234567311, usr=dict(user_id="account-991"),
                   turn_analytics=dict(temporary_chat=True, time_since_prompt_sent_ms=211,
                                       conversation_id="conversation-916"))
        url = "https://claude.ai/api/v2/rum"
        data = [entry("https://chatgpt.com/ces/v1/telemetry/intake", gpt),
                entry(url, claude), entry(url, dict(claude, date=1234567411)),
                entry(url, dict(claude, context={"chat.is_incognito": False})),
                entry("https://unrelated.invalid/api/v2/rum", claude),
                entry(url, dict(claude, date=None))]
        result = extract([{"log": {"entries": data}}])
        rows = result["estimated_private_turns"]
        self.assertEqual([r["since_first_send_ms"] for r in rows], [0, 100, 300])
        self.assertEqual(rows[0]["conversation"], rows[2]["conversation"])
        self.assertEqual(result["coverage"]["incomplete_records"], 1)
        for secret in ["account-", "workplace-", "conversation-", "1234567", "https://"]:
            self.assertNotIn(secret, json.dumps(result))
