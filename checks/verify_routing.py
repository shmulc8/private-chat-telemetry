"""Verify public client code snapshots offline or restore just the six named assets.
Does not submit telemetry, read browser state, or require a signed-in session.
"""

import argparse
import hashlib
import csv
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
raw = root / "raw" / "routing"
manifest = root / "evidence/routing/routing-builds.csv"
parser = argparse.ArgumentParser()
parser.add_argument(
    "--restore",
    action="store_true",
    help="Fetch missing public bundles by exact URL and verify their digest",
)
opt = parser.parse_args()
blobs = {}
with manifest.open() as f:
    for row in csv.DictReader(f):
        path = raw / row["url"].split("/")[-1]
        if not path.exists() and opt.restore:
            b = subprocess.check_output(
                [
                    "curl",
                    "--disable",
                    "--proto",
                    "=https",
                    "--max-time",
                    "25",
                    "-fsS",
                    "--",
                    row["url"],
                ]
            )
            if hashlib.sha256(b).hexdigest() != row["sha256"]:
                raise ValueError("Public build changed: " + path.name)
            raw.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b)
        if not path.is_file():
            raise SystemExit("Missing " + path.name + ". See checks/README.md or use --restore.")
        b = path.read_bytes()
        if hashlib.sha256(b).hexdigest() != row["sha256"]:
            raise ValueError("Unexpected local digest: " + path.name)
        blobs[row["role"]] = b.decode()


def require(piece, *keys):
    for k in keys:
        if k not in piece:
            raise ValueError("Missing expected source marker: " + k)


g = blobs["event policy"]
marker = 'skip_upstream:"Turn exchange complete"!==n&&"ws stream summary"!==n'
i = g.index(marker)
require(
    g[i - 650 : i + 800],
    'endpoint:"/ces/v1/telemetry/intake"',
    "usr:{user_id:d.has(n)?void 0:o?.userID",
    'logger:{name:"turn-analytics"}',
)
start = g.rindex("d=new Set([", 0, i)
end = g.index("]);function", start, i)
for name in ["Turn exchange complete", "ws stream summary"]:
    if name in g[start:end]:
        raise ValueError("Event now in the user ID exclusion set")
    require(blobs["event construction"], 'message:"' + name + '"')
g = blobs["event construction"]
i = g.index('message:"Turn exchange complete"')
require(
    g[i : i + 1100],
    "turn_analytics:{conversation_id:",
    "temporary_chat:",
    "first_input_to_send_ms:",
    "server_ste_metadata:",
)
g = blobs["transport"]
i = g.index("ddforward=")
require(
    g[i - 180 : i + 420], "/api/v2/logs?", "body:e,signal:a.signal", "if(i.ok)", "i.body.cancel()"
)
print(
    "ChatGPT: two upstream-eligible names, ID rule, timing, log target and response cancellation verified."
)
c = blobs["RUM configuration"]
require(
    c,
    'site:"us5.datadoghq.com",service:"claude-ai",env:"production"',
    "beforeSend:ntB",
    "sessionReplaySampleRate:0",
    ".setUser({id:iN().account?.hasOwnBackend()?p.install_id:p.account.uuid,organization_id:y?.uuid",
)
i = c.index("https://browser-intake-us5-datadoghq.com")
require(
    c[i - 520 : i + 65],
    "proxy:",
    'n==="/api/v2/rum"',
    "build_ts=",
    "https://browser-intake-us5-datadoghq.com${r}",
)
require(
    blobs["RUM scrubbing"],
    "beforeScrub:",
    "afterScrub:",
    "rum_unscrubbable_dropped",
    "beforeSend:",
    "conversation_uuid:",
)
print("Claude: US5, two destination branches, user context and scrubbing code verified.")
print("These checks cannot observe proxy egress or records stored by a processor.")
