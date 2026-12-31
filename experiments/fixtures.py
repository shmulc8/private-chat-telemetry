"""Synthetic HAR fixtures used by test_analyzer.py. No production values."""

import base64
import gzip
import json


def post(url, body, status=None, *, blocked=False, encoding="base64"):
    raw = gzip.compress(json.dumps(body, separators=(",", ":")).encode())
    entry = {
        "request": {
            "method": "POST",
            "url": url,
            "postData": {"text": base64.b64encode(raw).decode(), "encoding": encoding},
        }
    }
    if status is not None:
        entry["response"] = {"status": status}
    if blocked:
        entry["_blockedReason"] = "inspector"
    return entry


def har():
    user, org, conversation, message = (
        "a1111111-1111-4111-8111-111111111111",
        "b2222222-2222-4222-8222-222222222222",
        "c3333333-3333-4333-8333-333333333333",
        "d4444444-4444-4444-8444-444444444444",
    )
    chatgpt_ref = {
        "user": {"userID": user, "email": "researcher@example.test"},
        "metadata": {
            "eventParams": {
                "userMessageMetadata": {
                    "id": message,
                    "conversation": {"id": conversation, "isTemporary": True},
                }
            }
        },
    }
    chatgpt_candidate = {
        "usr": {"user_id": user},
        "oai": {"skip_upstream": False},
        "turn_analytics": {
            "temporary_chat": True,
            "conversation_id": conversation,
            "server_ste_metadata": {"message_id": message},
        },
    }
    claude_ref = {
        "event_data": {
            "event_name": "chorus.conversation_created",
            "properties": {
                "account_uuid": user,
                "organization_uuid": org,
                "conversation_uuid": conversation,
                "incognito_mode": True,
            },
        }
    }
    claude_candidate = {
        "usr": {"id": user, "organization_id": org},
        "context": {"conversation_uuid": conversation, "is_incognito": True},
    }
    return {
        "log": {
            "entries": [
                post("https://claude.ai/api/event_logging/v2/batch", {"events": [claude_ref]}, 200),
                post("https://claude.ai/api/v2/rum", {"events": [claude_candidate]}, 202),
                post("https://chatgpt.com/ces/v1/rgstr", {"events": [chatgpt_ref]}, 202),
                post(
                    "https://chatgpt.com/ces/v1/telemetry/intake",
                    {"events": [chatgpt_candidate]},
                    202,
                ),
                post(
                    "https://browser-intake-us5-datadoghq.com/api/v2/rum",
                    {"events": [claude_candidate]},
                    blocked=True,
                ),
                {
                    "request": {
                        "method": "GET",
                        "url": "https://s-cdn.anthropic.com/images/1.gif?ui=a1111111-1111-4111-8111-111111111111&uu=e5555555-5555-4555-8555-555555555555&t=Claude&u=https%3A%2F%2Fclaude.ai%2Fnew%3Fincognito",
                    },
                    "_blockedReason": "inspector",
                },
                {
                    "request": {
                        "method": "GET",
                        "url": "https://s-cdn.anthropic.com/images/2.gif?ui=a1111111-1111-4111-8111-111111111111&t=Claude&u=https%3A%2F%2Fclaude.ai%2Fnew",
                    },
                    "response": {"status": 200},
                },
            ]
        }
    }
