"""Offline cross-check of public assets and redacted notes. No account access."""

import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = root / "evidence" / "ads"
raw = root / "raw" / "ads"
data = json.loads((base / "observations.json").read_text())
boot, load = data["bootstrap"], data["clean_load"]
layer, gate = load["selected_exposures"]
rows = boot["rows_with_id_type_ads_segment_id"]
assert len(rows) == 4 and sum(boot["counts_by_table"].values()) == 1729
assert any(
    row["key"] == layer["key"]
    and row["rule_id"] == layer["ruleID"]
    and layer["parameterName"] in row.get("sample_parameters", [])
    for row in rows
)
auth = boot["authenticated_ads_gate"]
assert (gate["key"], gate["ruleID"]) == (auth["key"], auth["rule_id"])
assert auth["value"] is False and auth["id_type"] == "userID"
checks = {
    "412512": [
        f'(e,"{layer["key"]}"),a=t&&e.checkGate("{gate["key"]}")',
        "authenticatedEnabled:a",
        "i?n.authenticatedEnabled:n.anonymousEnabled",
        f'imageStreamingEnabled:n.get("{layer["parameterName"]}",!1)',
    ],
    "602065": ["{adsSegmentId:l}=r", "ads_segment_id:String(l)", "ads_segment_id:l,auth_status:"],
    "878089": ["adsSegmentId:u.number().int().min(1).max(1e4).optional()"],
    "903884": ["targetingRequest?.adsSegmentId", "ads_segment_id:String(d)", "ads_segment_id:d}"],
}
for line in (base / "assets.sha256").read_text().splitlines():
    digest, name = line.split()
    body = (raw / Path(name).name).read_bytes()
    assert hashlib.sha256(body).hexdigest() == digest, name
    for token in checks.pop(Path(name).name.split(".")[0]):
        assert token.encode() in body, (name, token)
assert not checks
print("Four public bundles verified. Transcribed exposure keys match the recorded config and code.")
print(
    "No authenticated capture retained. This does not independently verify the live observations."
)


def recorded(name):
    return json.loads((base / name).read_text())


control = recorded("logged-out.json")
observed = recorded("assignment.json")
assert control["auth_status"] == "logged_out" and not any(control["segment_present"].values())
assert set(control["segment_definitions"]) == {x["key"] for x in rows}
assert observed["me_segment_number_equals_statsig_context_and_custom"]
assert observed["document_precedes_me"] and not observed["truncated"]
assert observed["hydrate_ads_segment_id_from_me_enabled"] is False
assert observed["authenticated_ads_gate"] is False
assets = recorded("startup.json") + recorded("ad-related.json")
refs = {}
for asset in assets:
    name = asset["name"]
    body = (raw / name).read_bytes()
    assert hashlib.sha256(body).hexdigest() == asset["sha256"], name
    count = len(re.findall(rb"ads_?segment(?:_?user)?_?id", body, re.I))
    if count:
        refs[name] = count
    if name.startswith("733492."):
        assert all(
            t in body
            for t in (b"bazaar_personalization_enabled", b"/bazaar/preferences", b"/bazaar/profile")
        )
        assert not count
assert refs == observed["app_script_scan"]["literal_hits"]
print(f"{len(assets)} archived public files checked. Literal hits agree with the browser tally.")
print("Logged-out and Business records list the same four keys. Only Business supplied a segment.")
