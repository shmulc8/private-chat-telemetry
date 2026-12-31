"""Verify the published counts and offline examples. No network or account required."""

from pathlib import Path
import csv
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "evidence"


def require(condition, description):
    if not condition:
        raise ValueError(description)


def rows(path):
    with (DATA / path).open(encoding="utf-8", newline="") as source:
        result = list(csv.DictReader(source))
    require(result and all(None not in r and None not in r.values() for r in result), path)
    return result


def total(group, key):
    return sum(int(r[key]) for r in group)


def matched():
    actions = {r["trial"]: r for r in rows("matched/actions.csv")}
    events = rows("matched/events.csv")
    sends = [r for r in events if r["submitted_ms"]]
    require(len(events) == 15 and len(sends) == 8 and total(sends, "private") == 4, "Send counts")
    deltas = [int(r["submitted_ms"]) - int(actions[r["trial"]]["click_ms"]) for r in sends]
    require((min(deltas), max(deltas)) == (41, 136), "Click offsets")
    require(
        all(bool(r["submitted_ms"]) == bool(actions[r["trial"]]["click_ms"]) for r in events),
        "Control mismatch",
    )
    require(len("For test CedarTrail72Q reply with only OK. No tools.") == 52, "Prompt length")
    for r in rows("matched/chatgpt.csv"):
        private = actions[r["trial"]]["mode"] == "temporary"
        vals = [int(r[k]) for k in ("email_cid", "email_mid", "email_both", "email_either")]
        require(int(r["email_both_temporary_true"]) == int(private), "Temporary finish flag")
        require(vals == ([17, 8, 6, 19] if private else [41, 6, 4, 43]), "ChatGPT IDs")
    for r in rows("matched/claude.csv"):
        private = actions[r["trial"]]["mode"] == "incognito"
        require(int(r["sent_has_cid"]) == int(not private) and r["creation_has_cid"] == "1",
                "Claude send and creation comparison")
        if private:
            require(
                (
                    r["rum_cid_account_org"],
                    r["rum_cid_incognito_true"],
                    r["rum_cid_same_view_as_histogram"],
                )
                == ("13", "7", "13"),
                "Claude link",
            )
    print("Matched trials: 8 sends, 4 private, 7 controls. Click offsets 41–136 ms.")


def routing():
    hosts = rows("routing/destinations.csv")
    require((total(hosts, "http_requests"), total(hosts, "posts")) == (2562, 129), "Destinations")
    require(
        {r["mode"]: r["http_requests"] for r in hosts if r["host"] == "s-cdn.anthropic.com"}
        == {"Incognito": "2", "Standard": "2"},
        "Sift counts",
    )
    monitor = rows("routing/monitoring.csv")
    require(
        [total(monitor, k) for k in ("events", "prompt_marker_matches", "plaintext_email_matches")]
        == [341, 0, 0],
        "Monitoring",
    )
    flags = rows("routing/private-flags.csv")
    passed = [r for r in flags if r["skip_upstream"] == "false"]
    require(total(flags, "count") == 13 and total(passed, "count") == 3, "Skip flags")
    require(
        sum(r["temporary_chat"] == r["submitted_message_id_matches"] == "true" for r in passed)
        == 1,
        "Temporary flag",
    )
    attempts = rows("routing/fallback.csv")
    direct = [r for r in attempts if r["destination"] == "browser-intake-us5-datadoghq.com"]
    decoded = [r for r in direct if r["events"]]
    require(
        len(direct) == 5
        and len(decoded) == 3
        and all(r["blocked_reason"] == "inspector" and not r["simulated_http"] for r in direct),
        "Blocks",
    )
    require(
        [
            total(decoded, k)
            for k in (
                "events",
                "account_and_org",
                "with_conversation",
                "with_conversation_and_incognito_true",
            )
        ]
        == [119, 116, 4, 2],
        "ID counts",
    )
    group = [r for r in attempts if r["decoded_body_group"] == "A"]
    require(
        [r["retry_count"] for r in group] == ["", "1", "2", "3"]
        and [r["simulated_http"] for r in group] == ["503", "503", "503", ""]
        and group[-1] == direct[0],
        "Retry transition",
    )
    require(
        int(decoded[1]["t_ms"]) - int(decoded[0]["t_ms"]) == 16
        and [r["marker"] for r in decoded] == ["", "retries", "refused"],
        "Cause markers",
    )
    print(
        "Routing: 2,562 ordinary HTTP requests. Separate trial: 5 blocked Datadog attempts, 3 readable."
    )


def chatgpt_browser_checks():
    windows = rows("chatgpt-fingerprints/windows.csv")
    destinations = rows("chatgpt-fingerprints/destinations.csv")
    modes = {"standard": 736, "temporary": 764}
    for data in (windows, destinations):
        require({r["mode"] for r in data} == set(modes), "Browser check modes")
    for mode, http in modes.items():
        phases = [r for r in windows if r["mode"] == mode]
        hosts = [r for r in destinations if r["mode"] == mode]
        actions = ["empty_reload", "draft", "exchange", "after_exchange_reload"]
        if mode == "temporary":
            actions.insert(0, "toggle_on")
        require([r["action"] for r in phases] == actions, "Browser check actions")
        end = 0
        for r in phases:
            start, stop = int(r["start_ms"]), int(r["end_ms"])
            require(start == end and start < stop and r["main_buffer_gaps"] == "0", "Browser check timing")
            end = stop
            is_reload = r["action"].endswith("_reload")
            expected = ("1", "1", "opaque", "no") if is_reload else ("0", "0", "", "")
            require((r["jsd_posts"], r["jsd_remote_finished_200"], r["jsd_body"],
                     r["device_header_visible_on_jsd"]) == expected, "Cloudflare observations")
        require(len(hosts) == 3 and {r["host"] for r in hosts} == {
            "chatgpt.com", "cdn.platform.openai.com", "ws.chatgpt.com"
        }, "Browser check destinations")
        require(all(r["host"] == "chatgpt.com" or r["POST"] == "0" for r in hosts),
                "ChatGPT POST destinations")
        require(total(hosts, "GET") + total(hosts, "POST") == http, "HTTP starts")
        require(total(hosts, "websocket_created") == 6, "Socket starts")
        require(total(phases, "request_and_socket_starts") == http + 6, "Window totals")
    require(total(destinations, "POST") == 71, "POST count")
    print("ChatGPT Business: 1,500 HTTP starts, 12 socket starts, 4 opaque Cloudflare checks.")


def earlier():
    data = rows("early/counts.csv")
    for service, expected in [
        ("Claude", (261, 0)),
        ("Gemini", (177, 0)),
        ("ChatGPT Business", (402, 400)),
    ]:
        selected = [
            r
            for r in data
            if r["service"] == service
            and (service != "ChatGPT Business" or r["path"].endswith("/rgstr"))
        ]
        require(
            (total(selected, "records"), total(selected, "with_account_email")) == expected, service
        )
    upload = rows("early/content-batches.csv")
    require(
        total(upload, "rgstr_events") == 768 and total(upload, "uploaded_file_id") == 10, "File IDs"
    )
    require((DATA / "early/JuniperLedger57VQ.txt").stat().st_size == 90, "File size")
    assets = rows("devices/browser-assets.csv")
    require(
        len(assets) == 22
        and sum(r["20.3155.1_bytes"] == r["20.3155.2_bytes"] == "0" for r in assets) == 20,
        "Wrapper inventory",
    )
    history = rows("devices/release-history.csv")
    require(
        len(history) == 17 and sum(int(r["bin_bytes"]) > 0 for r in history) == 6, "Release history"
    )
    obs = json.loads((DATA / "ads/observations.json").read_text())["clean_load"]
    require(
        obs["events"] == 131
        and obs["events_with_both_segment_fields_matching_bootstrap_and_populated_email"] == 130,
        "Segment",
    )
    print("Earlier counts: idle email, upload, ads field and desktop inventory checked.")


def links():
    for p in ROOT.rglob("*.md"):
        if set(p.relative_to(ROOT).parts).intersection({"raw", ".git", ".venv", "private"}):
            continue
        for target in re.findall(r"\]\((?!https?://)([^)]+)\)", p.read_text(encoding="utf-8")):
            require(
                (p.parent / target.partition("#")[0]).exists(),
                f"Broken link from {p.name}: {target}",
            )


def run(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=ROOT, check=True)


if __name__ == "__main__":
    if sys.flags.optimize:
        sys.exit("Run without -O so all assertion checks are enabled.")
    sys.stdout.reconfigure(line_buffering=True)
    matched()
    run("experiments/score_timing.py")
    routing()
    chatgpt_browser_checks()
    earlier()
    links()
    run("checks/requests.py")
    run("checks/receipt.py")
    run("checks/sift.py")
    run("checks/sift_multiturn.py")
    run("-m", "unittest", "discover", "-s", "experiments")
    run("timeline/build.py")
    run("timeline/timing_figure.py")
    print("Offline checks passed. This verifies the supplied data, not the original traffic.")
