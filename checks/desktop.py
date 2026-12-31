"""Static comparison of two public macOS universal ZIPs. No app code is run."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import plistlib
import struct
import sys
from zipfile import ZipFile

RAW = Path(__file__).resolve().parents[1] / "raw" / "desktop"
RELEASES = [
    (
        "previous",
        "20.3155.1",
        "36341367c8cb1f07dc05a61b28902830e86018f4",
        "0b9b6cd05c500d56c5bb2ac48a2fdbd3e13206d7e8577eb3d49cef2da717bea4",
    ),
    (
        "patched",
        "20.3155.2",
        "1847149e60d3b83cb48e04053a2fc80581d4eea5",
        "bfecf16efbe5aa6566d5edd901e83cc1d207ab84c561171f561c5fb843b7576b",
    ),
]


def inspect(archive, info, name):
    path = "Resources/" + name
    data = archive.read("Claude.app/Contents/" + path)
    header = data[16 : 16 + struct.unpack_from("<I", data, 12)[0]]
    if sha256(header).hexdigest() != info["ElectronAsarIntegrity"][path]["hash"]:
        raise ValueError("ASAR header mismatch")
    files = json.loads(header)["files"]
    entry = files.get("resources", {}).get("files", {}).get("umber-finch.bin")
    size, digest = "absent", ""
    if entry is not None:
        start = 8 + struct.unpack_from("<I", data, 4)[0] + int(entry["offset"])
        size = entry["size"]
        digest = sha256(data[start : start + size]).hexdigest()
        if digest != entry["integrity"]["hash"]:
            raise ValueError("File hash mismatch")
    return [
        name,
        sha256(data).hexdigest(),
        size,
        digest,
        data.count(b"umber-finch"),
        data.count(b"umberFinch"),
        data.count(b"device_check_token"),
    ]


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "version",
            "archive",
            "archive_sha256",
            "umber_finch_bin_bytes",
            "umber_finch_bin_sha256",
            "umber-finch_hits",
            "umberFinch_hits",
            "device_check_token_hits",
            "zip_sha256",
            "url",
        ]
    )
    for label, version, commit, expected in RELEASES:
        url = f"https://downloads.claude.ai/releases/darwin/universal/{version}/Claude-{commit}.zip"
        path = RAW / (label + ".zip")
        if not path.is_file():
            raise SystemExit(f"Download {url} to {path}")
        digest = sha256()
        with path.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise ValueError(f"ZIP hash mismatch for {version}")
        with ZipFile(path) as archive:
            info = plistlib.loads(archive.read("Claude.app/Contents/Info.plist"))
            if info["CFBundleVersion"] != version:
                raise ValueError("Version mismatch")
            for name in ("app.asar", "ion-dist.asar"):
                writer.writerow([version, *inspect(archive, info, name), expected, url])


if __name__ == "__main__":
    main()
