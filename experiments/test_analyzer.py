import unittest

from analyzer import analyze_har
from fixtures import har


class AnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.result = analyze_har(har())

    def test_stream_counts_and_exact_matches(self):
        self.assertEqual(self.result["product_or_registration_posts"], 2)
        self.assertEqual(self.result["claude_distinct_private_references"], 1)
        self.assertEqual(self.result["claude_monitoring_candidates"], 2)
        self.assertEqual(self.result["claude_first_party_monitoring_exact_matches_http_2xx"], 1)
        self.assertEqual(self.result["claude_direct_intake_exact_matches_blocked"], 1)
        self.assertEqual(self.result["chatgpt_distinct_private_references"], 1)
        self.assertEqual(self.result["chatgpt_first_party_monitoring_exact_matches_http_2xx"], 1)

    def test_202_followed_by_abort(self):
        capture = har()
        capture["log"]["entries"][3]["response"]["_error"] = "net::ERR_ABORTED"
        result = analyze_har(capture)
        self.assertEqual(
            result["chatgpt_first_party_monitoring_exact_matches_http_2xx_then_aborted"], 1
        )
        self.assertEqual(result["chatgpt_first_party_monitoring_exact_matches_http_2xx"], 0)

    def test_rum_lookup_excludes_chatgpt_and_direct(self):
        capture = har()
        del capture["log"]["entries"][1]
        self.assertEqual(analyze_har(capture)["sift_ui_matching_rum_usr_id"], 0)

    def test_query_value_is_not_a_mode_flag(self):
        capture = har()
        r = capture["log"]["entries"][5]["request"]
        r["url"] = r["url"].replace("%3Fincognito", "%3Fq%3Dincognito")
        self.assertEqual(analyze_har(capture)["sift_incognito_with_matching_rum_user"], 0)

    def test_true_incognito_image_requires_a_successful_gif(self):
        capture = har()
        image = capture["log"]["entries"][5]
        image["request"]["url"] = image["request"]["url"].replace(
            "%3Fincognito", "%3Fincognito%3Dtrue"
        )
        image.pop("_blockedReason")
        image["response"] = {"status": 200, "content": {"mimeType": "image/gif"}}
        result = analyze_har(capture)
        self.assertEqual(result["sift_incognito_url_fields"], 1)
        self.assertEqual(result["sift_incognito_ui_matching_rum_usr_id_http_200_gif"], 1)

    def test_ambiguous_mode_and_duplicate_image_are_excluded(self):
        capture = har()
        image = capture["log"]["entries"][5]
        image["request"]["url"] = image["request"]["url"].replace(
            "%3Fincognito", "%3Fincognito%3Dtrue%26incognito%3Dfalse"
        )
        image.pop("_blockedReason")
        image["response"] = {"status": 200, "content": {"mimeType": "image/gif"}}
        capture["log"]["entries"].append(image.copy())
        result = analyze_har(capture)
        self.assertEqual(result["sift_incognito_url_fields"], 0)
        self.assertEqual(result["sift_mode_unknown"], 2)
        self.assertEqual(result["sift_incognito_ui_matching_rum_usr_id_http_200_gif"], 0)

    def test_spoofed_page_host_is_not_incognito(self):
        capture = har()
        image = capture["log"]["entries"][5]
        image["request"]["url"] = image["request"]["url"].replace(
            "claude.ai%2Fnew%3Fincognito", "claude.ai.example%2Fnew%3Fincognito"
        )
        image.pop("_blockedReason")
        image["response"] = {"status": 200, "content": {"mimeType": "image/gif"}}
        result = analyze_har(capture)
        self.assertEqual(result["sift_incognito_url_fields"], 0)
        self.assertEqual(result["sift_incognito_ui_matching_rum_usr_id_http_200_gif"], 0)

    def test_cached_blocked_and_repeated_gifs(self):
        import copy
        data = har()
        entries = data["log"]["entries"]
        cached = copy.deepcopy(entries[5])
        cached.pop("_blockedReason")
        cached["response"] = {"status": 200, "content": {"mimeType": "image/gif"},
                              "_fromDiskCache": True}
        metric = "sift_incognito_ui_matching_rum_usr_id_http_200_gif"
        entries.append(cached)
        self.assertEqual(analyze_har(data)[metric], 0)
        actual = copy.deepcopy(cached)
        del actual["response"]["_fromDiskCache"]
        entries.extend([actual, copy.deepcopy(actual)])
        self.assertEqual(analyze_har(data)[metric], 1)
        entries[1]["response"]["status"] = 403
        self.assertEqual(analyze_har(data)[metric], 0)

    def test_exact_id_mismatch_does_not_join(self):
        from fixtures import post

        rows = har()["log"]["entries"]
        rows[4] = post(
            rows[4]["request"]["url"],
            {
                "usr": {
                    "id": "a1111111-1111-4111-8111-111111111111",
                    "organization_id": "b2222222-2222-4222-8222-222222222222",
                },
                "context": {
                    "chat.is_incognito": True,
                    "chat.conversation_uuid": "c3333333-3333-4333-8333-333333333330",
                },
            },
            blocked=True,
        )
        result = analyze_har({"log": {"entries": rows}})
        self.assertEqual(result["claude_monitoring_candidates"], 2)
        self.assertEqual(result["claude_direct_intake_exact_matches_blocked"], 0)

    def test_outcomes_are_separate(self):
        self.assertEqual(self.result["direct_intake_posts"], 1)
        self.assertEqual(self.result["direct_intake_blocked"], 1)
        self.assertEqual(self.result["first_party_monitoring_http_2xx"], 2)
        self.assertEqual(self.result["chatgpt_temporary_skip_upstream_false"], 1)
        self.assertEqual(self.result["chatgpt_email_both_ids_temporary_records"], 1)
        self.assertEqual(self.result["claude_rum_user_org_conversation_private"], 1)

    def test_sift_get_beacons_are_counted_without_post_body(self):
        self.assertEqual(self.result["sift_beacon_attempts"], 2)
        self.assertEqual(self.result["sift_beacon_blocked"], 1)
        self.assertEqual(self.result["sift_beacon_http_2xx"], 1)
        self.assertEqual(self.result["sift_identity_fields"], 2)
        self.assertEqual(self.result["sift_incognito_url_fields"], 1)
        self.assertEqual(self.result["sift_ui_matching_rum_usr_id"], 2)
        self.assertEqual(self.result["sift_generic_title_claude"], 2)

    def test_no_identifiers_or_values_are_returned(self):
        rendered = repr(self.result)
        for value in ("a1111111-1111-4111-8111-111111111111", "researcher@example.test", "Claude"):
            self.assertNotIn(value, rendered)

    def test_placeholders_are_not_matches(self):
        synthetic = har()
        from fixtures import post

        synthetic["log"]["entries"].append(
            post(
                "https://claude.ai/api/event_logging/v2/batch",
                {
                    "events": [
                        {
                            "event_data": {
                                "event_name": "chorus.conversation_created",
                                "properties": {
                                    "account_uuid": "placeholder-user",
                                    "organization_uuid": "removed-org",
                                    "conversation_uuid": "masked-conversation",
                                    "incognito_mode": True,
                                },
                            }
                        }
                    ]
                },
                200,
            )
        )
        self.assertEqual(analyze_har(synthetic)["claude_distinct_private_references"], 1)

    def test_non_https_and_wrong_host_are_ignored(self):
        synthetic = har()
        synthetic["log"]["entries"].append(
            {
                "request": {
                    "method": "GET",
                    "url": "http://s-cdn.anthropic.com/images/3.gif?ui=bad-value&t=Claude&u=https%3A%2F%2Fclaude.ai%2Fnew%3Fincognito",
                },
                "response": {"status": 200},
            }
        )
        synthetic["log"]["entries"].append(
            {
                "request": {
                    "method": "GET",
                    "url": "https://not-s-cdn.anthropic.com/images/4.gif?ui=bad-value&t=Claude&u=https%3A%2F%2Fclaude.ai%2Fnew%3Fincognito",
                },
                "response": {"status": 200},
            }
        )
        result = analyze_har(synthetic)
        self.assertEqual(result["sift_beacon_attempts"], 2)

    def test_missing_body_is_unreadable(self):
        synthetic = har()
        synthetic["log"]["entries"].append(
            {
                "request": {"method": "POST", "url": "https://claude.ai/api/v2/rum"},
                "response": {"status": 202},
            }
        )
        self.assertEqual(analyze_har(synthetic)["unreadable_relevant_bodies"], 1)

    def test_exact_matches_keep_each_transport_outcome(self):
        from fixtures import post

        synthetic = har()
        event = {
            "usr": {
                "id": "a1111111-1111-4111-8111-111111111111",
                "organization_id": "b2222222-2222-4222-8222-222222222222",
            },
            "context": {
                "conversation_uuid": "c3333333-3333-4333-8333-333333333333",
                "is_incognito": True,
            },
        }
        synthetic["log"]["entries"].append(
            post("https://claude.ai/api/v2/rum", {"events": [event]}, 403)
        )
        synthetic["log"]["entries"].append(
            post("https://browser-intake-us5-datadoghq.com/api/v2/rum", {"events": [event]})
        )
        result = analyze_har(synthetic)
        self.assertEqual(result["claude_first_party_monitoring_exact_matches_http_response"], 1)
        self.assertEqual(result["claude_direct_intake_exact_matches_unknown"], 1)


if __name__ == "__main__":
    unittest.main()
