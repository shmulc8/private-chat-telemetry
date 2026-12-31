"""Audit the nine published redacted excerpts. No browser or network required."""
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "evidence" / "requests" / "excerpts.json"
# SHA-256 of JSON.stringify(projection) calculated in memory before export.
DIGEST = "3b7959dd66ca993ab06385df234780ad7de89e0b63b945c5a4ec1097a9c821ac"


def check(ok, name):
    if not ok:
        raise ValueError(name)


def one(values, name):
    values = set(values)
    check(len(values) == 1 and all(values), name)
    return next(iter(values))


def events(batch):
    indices = [i for i, _ in batch["selected"]]
    check(len(indices) == len(set(indices)) and
          all(type(i) is int and 0 <= i < batch["count"] for i in indices), "row index")
    return [event for _, event in batch["selected"]]


def audit(data):
    normal, normal_ref, private, private_ref, rum, product, first, second, register = data
    for i, row in enumerate(data):
        expected = "C-normal" if i < 2 else "C-private" if i < 6 else "G-private"
        check(row["load"] == expected, "load mismatch")
        response = row["response"]
        check(response["remote"] is True and response["cache"] is False, "network")
        check(response["status"] == (200 if i in (0, 2, 5) else 202), "HTTP status")
        check(response["end"] == ("failed" if i in (6, 7) else "finished"), "CDP outcome")
        if i not in (0, 2):
            check(row["method"] == "POST" and row["bytes"] > 0 and events(row), "batch")

    user = one([normal["query"]["ui"], private["query"]["ui"]], "account across loads")
    for img, ref, suffix in [(normal, normal_ref, ""), (private, private_ref, "?incognito=true")]:
        check(img["method"] == "GET" and img["query"]["u"] == "https://claude.ai/new"+suffix,
              "page in image query")
        check(img["query"]["t"] == "Claude" and img["response"]["gif"] == [43, 1, 1]
              and img["response"]["mime"] == "image/gif" and img["response"]["transfer"] > 0,
              "image response")
        check(img["load"] == ref["load"] and events(ref)[0]["usr"]["id"] == user,
              "same-load user match")
    org = one([events(ref)[0]["usr"]["organization_id"] for ref in (normal_ref, private_ref)],
              "organization")
    sent, created = [], []
    for event in events(product):
        d = event["event_data"]
        p = d["properties"]
        check(d["account_uuid"] == p["account_uuid"] == user and
              d["organization_uuid"] == p["organization_uuid"] == org, "product user")
        keys = event["property_keys"]
        check(set(p).issubset(keys) and len(keys) == len(set(keys)), "property inventory")
        check(p["incognito_mode"] is True, "product mode")
        if d["event_name"] == "claudeai.message.sent":
            check("conversation_uuid" not in keys and p["is_incognito"] is True,
                  "send schema")
            sent.append(p["message_index"])
        elif d["event_name"] == "chorus.conversation_created":
            created.append(p["conversation_uuid"])
    check(sent == [0, 1] and len(created) == 1, "Claude turns")
    timers = events(rum)
    check(len(timers) == 2, "Claude timers")
    for index, timer in enumerate(timers):
        ctx = timer["context"]
        check(timer["action"]["target"]["name"] == "chat.time_to_first_token" and
              timer["usr"] == {"id": user, "organization_id": org} and
              ctx["chat.is_incognito"] is True and ctx["chat.message_index"] == index and
              ctx["chat.conversation_uuid"] == created[0], "Claude timer link")

    rows = events(register)
    email = one([x["user"]["email"] for x in rows], "email")
    uid = one([x["user"]["userID"] for x in rows], "ChatGPT user")
    params = [x["metadata"]["eventParams"] for x in rows]
    finishes = {x["userMessageMetadata"]["id"]: x["userMessageMetadata"]["conversation"]
                for x in params if x["@type"].endswith(".ChatgptTurnFinish")}
    exchanges = {x["requestId"]: x for x in params
                 if x["@type"].endswith(".ChatgptConversationTurnTurnExchangeComplete")}
    check(len(finishes) == len(exchanges) == 2 and len(rows) == 4, "ChatGPT turns")
    chat = one([c["id"] for c in finishes.values()], "Temporary chat")
    for i, batch in enumerate((first, second)):
        timer, = events(batch)
        t = timer["turn_analytics"]
        x = exchanges.pop(t["server_request_id"])
        server = x["serverMetadata"]
        check(timer["usr"]["user_id"] == uid and t["temporary_chat"] is True and
              finishes.pop(x["turnId"]) == {"id": chat, "isTemporary": True} and
              t["conversation_id"] == x["conversationId"] == chat, "ChatGPT identity")
        check(t["turn_trace_id"] == x["turnTraceId"] == server["turnTraceId"] and
              server["requestId"] == x["requestId"] and
              t["first_input_to_send_ms"] == x["firstInputToSendMs"] and
              t["server_ste_metadata"]["message_id"] == server["messageId"], "exchange join")
        check((x["turnId"] == server["messageId"]) == (i == 0), "follow-up distinction")
    return user, created[0], uid, email, chat


def verify():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    compact = json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    check(sha256(compact.encode()).hexdigest() == DIGEST, "redacted capture digest")
    user, conversation, uid, email, chat = audit(data)
    print("Redacted JSON matches the capture-time digest. Nine selected requests.")
    print(f"Claude: Sift ui = same-load usr.id ({user}) on two loads. "
          f"Conversation {conversation} in creation and both timers, absent from both send property lists.")
    print(f"ChatGPT: {uid}, {email}, {chat} in both finish events. "
          "Two server-message joins. Registration completed. Both timing requests failed after 202.")


if __name__ == "__main__":
    verify()
