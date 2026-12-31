"""Check the redacted comparison, exit rows and topic controls offline."""
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "evidence" / "receipt"


def read(name):
    with (BASE / name).open(encoding="utf-8", newline="") as f:
        result = list(csv.DictReader(f))
    check(result and all(None not in r and None not in r.values() for r in result), name)
    return result


def check(condition, description):
    if not condition:
        raise ValueError(description)


def total(rows, column):
    return sum(int(row[column]) for row in rows)


def verify():
    images = {r["trial"]: r for r in read("images.csv")}
    check(set(images) == {"C1", "C2", "C3", "C4", "C5a", "C5b"}, "image coverage")
    for key, row in images.items():
        private = key not in ("C4", "C5a")
        check(row["page"] == ("/new?incognito=true" if private else "/new"), "page")
        check(row["ui_equals_rum_usr_id"] == "true" and row["title"] == "Claude", "fields")
        check(row["network"] == row["finished"] == "true" and row["from_cache"] == "false",
              "network evidence")
        check(row["status"] == "200" and row["mime"] == "image/gif"
              and int(row["encoded_transfer_bytes"]) > 0, "response")
        if key.startswith("C5"):
            check(row["ui_alias"] == images["C5a"]["ui_alias"] != "", "within-tab match")
            check(0 < int(row["request_ms"]) < int(row["response_ms"]), "response order")
        else:
            check(row["ui_alias"] == images["C4"]["ui_alias"] != "", "across-tab match")
            if private:
                check(0 < int(row["before_input_ms"]) < int(row["before_send_ms"]), "input order")
    pixel = images["C5b"]
    check([pixel[k] for k in ("request_ms", "response_ms", "gif_body_bytes", "width_px",
                              "height_px")] == ["636", "779", "43", "1", "1"], "empty control")
    controls = read("controls.csv")
    check([r["observed_images"] for r in controls] == ["1", "0", "1"], "switch and reload")
    check(all(r["entered_text"] == r["clicked_send"] == r["buffer_gap"] == "false"
              for r in controls), "untouched page")
    check(int(controls[1]["observation_ms"]) >= 20000 and
          int(controls[2]["observation_ms"]) >= 60000, "observation windows")
    tls = json.loads((BASE / "tls.json").read_text())
    check(tls["host"] == "s-cdn.anthropic.com" and tls["explicit_dns_san"] is True
          and tls["organization"] == "Sift Science, Inc."
          and tls["common_name"] + "." in tls["cname"], "certificate and DNS")
    print("Empty Incognito reload: 200 response at 779 ms, 43-byte 1 x 1 GIF.")
    print("Same account alias in the two modes. Three more responses preceded input.")

    turns = read("turns.csv")
    batches = read("exit.csv")
    check(len(turns) == 6 and len(batches) == 10, "six tests and ten exit batches")
    for r in turns:
        text = (f"Fictional case {r['marker']}, topic: {r['subject']}. No tools. "
                f"Reply only with {r['marker']} spelled backwards.")
        check(len(text) == int(r["body_chars"]) == 97, "prompt length")
        check(r["app_marker_and_topic"] == r["visible_reversed_reply"] == "true", "control")
        group = [b for b in batches if b["trial"] == r["trial"]]
        check(all(b["finished"] == "true" and b["http_status"] in ("200", "202")
                  for b in group), "exit transport")
        check(total(group, "matching_id_records") == int(r["exit_id_rows"]), "exit count")
        check(max(int(b["post_after_click_ms"]) for b in group)
              == int(r["last_post_after_exit_ms"]), "last matching POST")
        check(r["marker_or_topic_or_reply_hits"] == r["delete_requests"] == "0", "scope")
    for prefix, expected in (("G", (624, 60, 60)), ("C", (399, 26, 14))):
        sample = [r for r in turns if r["trial"].startswith(prefix)]
        check({r["subject"] for r in sample} == {"garden", "cancer", "layoff"}, "controls")
        check(tuple(total(sample, k) for k in ("analytics_rows", "exit_id_rows",
                                               "exit_identity_rows")) == expected, "counts")
    fresh = read("fresh.csv")
    check(total(fresh, "rows") == 126 and total(fresh, "marker_hits") == 0
          and total(fresh, "old_chat_id_hits") == 0, "fresh control")
    print("Six synthetic turns. 1,023 analytics rows. No tested text markers.")
    print("Checked transcribed observations only. For a live repeat see docs/verify-pixel.md.")


if __name__ == "__main__":
    verify()
