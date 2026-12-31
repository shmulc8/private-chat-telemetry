"""Rebuild turn order and group membership before loading the answer key."""
import csv
import math
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parents[1] / "evidence" / "interleaved"


def load(name):
    with (BASE / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def partition(values):
    labels = {}
    return [labels.setdefault(x, len(labels) + 1) for x in values]


def reconstruct(records):
    result = {}
    if any(r["service"] not in ("Claude", "ChatGPT") for r in records):
        raise ValueError("Unknown service")
    for service in ("Claude", "ChatGPT"):
        selected = [r for r in records if r["service"] == service]
        rows = []
        for r in selected:
            date, duration = float(r["date_ms"]), float(r["duration_ms"])
            if not math.isfinite(date) or not math.isfinite(duration) or duration < 0:
                raise ValueError("Invalid clock or duration")
            if r["private"] != "true" or r["account"] in ("", "-") or r["conversation"] in ("", "-"):
                raise ValueError("Missing private flag or IDs")
            if service == "Claude" and not r["org"]:
                raise ValueError("Missing Claude organization")
            rows.append((date - duration, r["conversation"]))
        rows.sort(key=lambda pair: pair[0])
        result[service] = ([t for t, _ in rows], partition(c for _, c in rows),
                           len({(r["account"], r["org"]) for r in selected}))
    return result


def score(prediction, actions, n):
    results = {}
    if len(actions) != 2 * n:
        raise ValueError("Wrong action count")
    for service, (estimates, groups, users) in prediction.items():
        observed = sorted((int(a["click_ms"]), a["tab"]) for a in actions if a["service"] == service)
        errors = [round(abs(t - a[0]), 6) for t, a in zip(estimates, observed)]
        matched = groups == partition(a[1] for a in observed) and len(set(groups)) == 2
        ok = (len(estimates) == len(observed) == n and matched and users == 1
              and max(errors) <= 250 and len(set(estimates)) == n)
        results[service] = dict(groups=groups, errors=errors, passed=ok)
    return results


def transport(records):
    return bool(records) and all(
        r["http"] == "202" and r["finished"] == ("true" if r["service"] == "Claude" else "false")
        for r in records
    )


if __name__ == "__main__":
    success = True
    for prefix, size in [("exploratory", 3), ("prospective", 4)]:
        data = load(prefix + "-monitoring.csv")
        estimates = reconstruct(data)
        results = score(estimates, load(prefix + "-clicks.csv"), size)
        print(prefix, "recorded HTTP outcomes:", "as reported" if transport(data) else "mismatch")
        success &= transport(data)
        for service, result in results.items():
            errors = result["errors"]
            print(service, "groups", result["groups"], "abs ms", errors,
                  "median", round(median(errors), 3) if errors else None,
                  "max", max(errors, default=None), "pass" if result["passed"] else "miss")
            success &= result["passed"]
    raise SystemExit(0 if success else 1)
