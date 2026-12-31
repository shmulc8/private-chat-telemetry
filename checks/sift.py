"""Offline checks on the published observation ledger. No browser or network access."""

from collections import Counter
from pathlib import Path
import csv


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(rows):
    require(len(rows) == 20, "Unexpected ledger length")
    require(Counter(r["tab"] for r in rows) == {"A": 8, "B": 7, "C": 5}, "Tab coverage")
    counts = Counter()
    private = set()
    for tab in "ABC":
        group = [r for r in rows if r["tab"] == tab]
        require(group[-1]["action"] == "end", "Missing cutoff")
        for i, r in enumerate(group):
            require(None not in r and None not in r.values(), "Malformed CSV row")
            start = int(r["action_ms"])
            end = int(group[i + 1]["action_ms"]) if i + 1 < len(group) else start + 1
            require(0 <= start < end, "Action order")
            require(r["sdk_http"] in ("", "200", "304"), "Unexpected script status")
            if not r["image_ms"]:
                require(not any(list(r.values())[4:]), "Unexpected image fields")
                continue
            require(start <= int(r["image_ms"]) < end, "Image outside action window")
            require(r["blocked_reason"] == "inspector", "Missing browser block")
            require(
                (r["version"], r["parameters"], r["title"]) == ("122", "78", "Claude"),
                "Image shape",
            )
            require(
                all(r[k] == "yes" for k in ("ui_match", "uu_same", "S_same")), "Identity comparison"
            )
            require(
                all(r[k] == "no" for k in ("synthetic_match", "chat_id_match")), "Content check"
            )
            counts[r["page_path"]] += 1
            if r["page_path"] == "/new?incognito":
                private.add(r["action"])
    require(counts == {"/new": 5, "/new?incognito": 3}, "Page counts")
    require(
        private == {"incognito_reload", "incognito_reload_again", "empty_incognito_direct"},
        "Incognito transitions",
    )
    require(sum(bool(r["sdk_http"]) for r in rows) == 8, "Script count")
    print("Ledger consistent: 8 blocked images, 5 standard URLs, 3 Incognito URLs.")
    print(
        "Checks redacted records only. Original field matches require a fresh browser observation."
    )


if __name__ == "__main__":
    with (Path(__file__).resolve().parents[1] / "evidence/routing/sift.csv").open(
        newline="", encoding="utf-8"
    ) as f:
        check(list(csv.DictReader(f)))
