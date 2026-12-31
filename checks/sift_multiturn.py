"""Cross-check the redacted Sift observations. Never reads browser data or writes files."""

import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "evidence" / "sift-multiturn"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    require(rows and all(None not in r and None not in r.values() for r in rows), name)
    return rows


def check():
    phases = read("phases.csv")
    images = read("images.csv")
    fields = read("fields.csv")
    turns = ["draft_one", "exchange_one", "draft_two", "exchange_two"]
    order = {
        "A": ["empty_standard_reload", *turns, "titled_reload", "return_to_new"],
        "B": ["enable_incognito", "empty_incognito_reload", *turns, "active_incognito_reload",
              "exit_incognito", "empty_incognito_same_url", "exit_control"],
    }
    require({r["tab"] for r in phases} == set(order), "Unexpected tabs")
    for tab, names in order.items():
        group = [r for r in phases if r["tab"] == tab]
        require([r["phase"] for r in group] == names, "Action order")
        end = 0
        for r in group:
            start, stop = int(r["start_ms"]), int(r["end_ms"])
            require(start == end and stop > start and r["buffer_gaps"] == "0", "Window coverage")
            end = stop
            require(r["sdk_http"] in {"", "200", "304"}, "SDK status")
            if r["phase"] in turns:
                require(not r["sdk_http"] and not r["image_http"], "Traffic during a turn")
            if r["image_http"]:
                require(r["image_http"] == "200" and int(r["transfer_bytes"]) > 0, "Image response")
                require(0 <= int(r["image_start_ms_from_action"]) < stop - start, "Image timing")
            else:
                require(not any(r[k] for k in ("transfer_bytes", "image_start_ms_from_action",
                                               "embedded_path")), "Image fields without a response")
    pixels = [r for r in phases if r["image_http"]]
    require(len(pixels) == len(images) == 5, "Image count")
    require({r["phase"] for r in phases if r["sdk_http"]} == {
        "empty_standard_reload", "titled_reload", "empty_incognito_reload",
        "active_incognito_reload", "empty_incognito_same_url"}, "Script phases")
    require({r["phase"]: r["embedded_path"] for r in pixels} == {
        "empty_standard_reload": "/new", "return_to_new": "/new",
        "empty_incognito_reload": "/new?incognito=true",
        "active_incognito_reload": "/new?incognito", "empty_incognito_same_url": "/new?incognito",
    }, "Image controls")
    for p, r in zip(pixels, images):
        require(p["phase"] == r["phase"], "Cross-table phase match")
        require([r[k] for k in ("remote", "cache", "finished", "mime", "body_bytes", "width", "height")]
                == ["1", "0", "1", "image/gif", "43", "1", "1"], "Network GIF")
        require([r[k] for k in ("ui_matches_rum", "uu_alias", "S_alias", "title", "http_referrer")]
                == ["1", "B1", "S1", "Claude", "origin"], "Account, browser and page")
        require(all(r[k] == "0" for k in ("rf_present", "topic_or_prompt_hit", "reply_hit",
                "standard_title_hit", "chat_uuid_hit", "org_uuid_hit", "email_pattern_hit")),
                "Content or referrer observation")
        require(int(r["keys"]) == len(fields), "Query key count")
    keys = {r["key"] for r in fields}
    require(len(keys) == len(fields) == 78, "Distinct keys")
    require({"ui", "S", "uu", "cf", "fvch", "fad", "fmf", "inc", "t"} <= keys, "Signal keys")
    require(all(int(r["nonempty_images"]) == len(images) for r in fields), "Missing values")
    for column, expected in [("same_all_five", {"r", "u", "pf", "oh", "pfe"}),
                             ("same_active_vs_empty_bare_url", {"r", "pf"})]:
        require(all(r[column] in {"0", "1"} for r in fields), "Invalid comparison flag")
        changed = {r["key"] for r in fields if r[column] == "0"}
        require(changed == expected, column)
        print(f"{column}: {len(keys - changed)}/{len(keys)} equal. Varying keys: {', '.join(sorted(changed))}")
    print("Five Sift images, four exchanges, two tabs. Checked redacted tables only.")


if __name__ == "__main__":
    check()
