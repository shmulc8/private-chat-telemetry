"""Local HAR to anonymous relative timelines. No product or conversation requests."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
from urllib.parse import urlsplit
import zlib

from analyzer import _body, _field, _outcome, _real_identifier

ROUTES = {
    ("claude.ai", "/api/v2/rum"): "Claude",
    ("chatgpt.com", "/ces/v1/telemetry/intake"): "ChatGPT",
}


def selected(service, row):
    if service == "Claude":
        if (_field(row, "action.target.name") != "chat.time_to_first_token"
                or _field(row, "context.chat.is_incognito") is not True):
            return None
        paths = ("usr.id", "usr.organization_id", "context.chat.conversation_uuid")
        duration = _field(row, "context.duration_ms")
    else:
        if _field(row, "turn_analytics.temporary_chat") is not True:
            return None
        paths = ("usr.user_id", "turn_analytics.conversation_id")
        duration = _field(row, "turn_analytics.time_since_prompt_sent_ms")
    identities = tuple(_field(row, k) for k in paths)
    date = row.get("date")
    if not all(_real_identifier(x) for x in identities):
        raise ValueError("Missing identifiers")
    if not all(type(x) in (int, float) and math.isfinite(x) and x >= 0 for x in (date, duration)):
        raise ValueError("Invalid time")
    return date - duration, identities[:-1], identities[-1]


def extract(hars):
    stats = Counter()
    turns = []
    for har in hars:
        for entry in har["log"]["entries"]:
            request = entry.get("request") or {}
            if request.get("method") != "POST":
                continue
            url = urlsplit(request.get("url") or "")
            service = ROUTES.get((url.hostname, url.path))
            if url.scheme != "https" or url.port not in (None, 443) or not service:
                continue
            stats["selected_posts"] += 1
            try:
                rows = _body(request)
            except (KeyError, ValueError, TypeError, AttributeError, zlib.error, OSError):
                stats["unreadable_posts"] += 1
                continue
            for row in rows:
                try:
                    hit = selected(service, row)
                except (ValueError, OverflowError):
                    stats["incomplete_records"] += 1
                    continue
                if hit:
                    turns.append((*hit, service, _outcome(entry)))
    # Assign numbers only after sorting. Never include an absolute timestamp,
    # request order, raw identifier, URL, or arbitrary event text in the output.
    aliases, result = {}, []
    min_time = min((t[0] for t in turns), default=0)
    for when, user, chat, service, outcome in sorted(turns, key=lambda t: t[0]):
        account = aliases.setdefault(("account", service, user), len(aliases) + 1)
        group = aliases.setdefault(("chat", service, chat), len(aliases) + 1)
        result.append(dict(service=service, account=account, conversation=group,
                           since_first_send_ms=round(when - min_time, 3),
                           outcome=outcome))
    return {"coverage": dict(stats), "estimated_private_turns": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("har", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        result = extract(json.loads(p.read_text(encoding="utf-8")) for p in args.har)
    except (OSError, TypeError, AttributeError, KeyError, ValueError, OverflowError, RecursionError):
        parser.error("HAR could not be read. No conclusion.")
    print(json.dumps(result, indent=2))
    stats = result["coverage"]
    if stats.get("unreadable_posts") or stats.get("incomplete_records") or not result["estimated_private_turns"]:
        raise SystemExit("Incomplete or empty capture. No negative conclusion.")


if __name__ == "__main__":
    main()
