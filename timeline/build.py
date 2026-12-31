"""Check redacted trial summaries and build the offline timeline."""

import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent
evidence = root.parent / "evidence" / "matched"


def read(stem):
    with (evidence / (stem + ".csv")).open() as stream:
        rows = list(csv.DictReader(stream))
    assert all(None not in r and None not in r.values() for r in rows)
    return {
        r["trial"]: {
            k: None if v == "" else float(v) if "." in v else int(v) if v.isdigit() else v
            for k, v in r.items()
        }
        for r in rows
    }


def infer(e):
    send = e["submitted_ms"]
    if send is None:
        return {"sent": False}
    dwell = e["first_input_to_send_ms"]
    return dict(
        sent=True,
        private=bool(e["private"]),
        begin=round(send - dwell) if dwell else None,
        method=None
        if e["total"] is None
        else {52: "typed", 0: "pasted"}.get(e["total"] - e["pointer"]),
        prepare_method={1: "typed", 52: "pasted"}.get(e["first_prepare_length"]),
    )


a, events, g, c = map(read, ["actions", "events", "chatgpt", "claude"])
assert len(a) == 15 and a.keys() == events.keys()
assert len(c) == len(g) == 4 and not c.keys() & g.keys()
data = []
for trial, e in events.items():
    guess = infer(e)
    t = a[trial]
    assert guess["sent"] == (t["click_ms"] is not None)
    if not guess["sent"]:
        continue
    assert guess["private"] == (t["mode"] != "standard")
    assert e["submitted_ms"] < e["render_or_first_text_ms"] < e["finish_ms"]
    assert 0 <= e["submitted_ms"] - t["click_ms"] <= 136
    if trial in g:
        x = g[trial]
        assert x["email_cid"] + x["email_mid"] - x["email_both"] == x["email_either"]
        assert x["email_both_temporary_true"] == e["private"]
        assert guess["prepare_method"] == t["input"] and guess["method"] is None
        assert 125 <= guess["begin"] - t["begin_ms"] <= 148
    else:
        x = c[trial]
        assert x["sent_has_cid"] == 1 - e["private"] and x["creation_has_cid"]
        assert x["creation_incognito_true"] == e["private"]
        assert (x["product_total"], x["product_pointer"]) == (e["total"], e["pointer"])
        assert guess["method"] == t["input"]
    data.append({**t, **e, **x, **guess})
assert len(data) == 8
assert sum(x["email"] for x in g.values()) == 1413
assert sum(x["registration_events"] for x in g.values()) == 1425
assert events["13"]["keydown"] == 54 and events["12"]["first_prepare_length"] == 1
html = (root / "template.html").read_text().replace("TRIAL_DATA", json.dumps(data))
(root / "index.html").write_text(html)
print("Verified 8 sends, 7 controls, mode flags, input contrasts and timeline events.")
