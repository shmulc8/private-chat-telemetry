"""Opt-in, local macOS Claude Desktop cache check. No network or raw output."""
import argparse
from collections import Counter
from email.utils import parsedate_to_datetime
from pathlib import Path
import re
import struct
from urllib.parse import parse_qs, urlsplit

HOST = b"https://s-cdn.anthropic.com/"
MAGIC = 0xfcfb6d1ba7725c30


def inspect(path, counts, dates):
    with path.open("rb") as f:
        head = f.read(24)
        if len(head) != 24 or struct.unpack_from("<Q", head)[0] != MAGIC:
            return
        size = struct.unpack_from("<I", head, 12)[0]
        if size == 0:
            counts["empty_keys"] += 1
            return
        if size > 1024 * 1024:
            counts["unsupported_key_length"] += 1
            return
        key = f.read(size)
        if HOST not in key:
            return
        suffix = key.split(HOST, 1)[1]
        if suffix.startswith(b"s.js"):
            counts["loader_keys"] += 1
            return
        if suffix.startswith(b"js/"):
            counts["versioned_path_keys"] += 1
            return
        if not re.match(rb"images/\d+\.gif\?", suffix):
            counts["other_host_keys"] += 1
            return
        counts["image_keys"] += 1
        values = parse_qs(suffix.partition(b"?")[2].decode("ascii", "replace"))
        counts["nonempty_title"] += bool(values.get("t"))
        counts["nonempty_ui"] += bool(values.get("ui"))
        page = urlsplit(values.get("u", [""])[0])
        if page.path.rstrip("/") == "/login":
            counts["login_page"] += 1
        elif re.match(r"^/chat/[^/]+", page.path):
            counts["chat_page"] += 1
        else:
            counts["other_page"] += 1
        # These are byte markers in the same entry, not a TLS verification.
        data = f.read(1024 * 1024)
        counts["http_200_marker"] += bool(re.search(rb"HTTP/[0-9.]+ 200\b", data))
        counts["sift_science_marker"] += b"Sift Science" in data
        match = re.search(rb"(?:\x00|\n)date:\s*([^\x00\r\n]{1,64})", data, re.I)
        if match:
            stamp = parsedate_to_datetime(match[1].decode("ascii")).date()
            if 2020 <= stamp.year <= 2100:
                dates.append(stamp)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-mac", required=True, action="store_true")
    parser.parse_args()
    root = Path.home() / "Library/Application Support/Claude"
    counts = Counter({k: 0 for k in ["directories", "files", "unreadable", "image_keys",
                      "login_page", "chat_page", "other_page", "nonempty_ui", "nonempty_title",
                      "http_200_marker", "sift_science_marker", "loader_keys", "versioned_path_keys"]})
    dates = []
    for folder in [root/"Cache.noindex/Cache_Data", *root.glob("Partitions/*/Cache.noindex/Cache_Data")]:
        if not folder.is_dir() or folder.resolve() != folder.absolute():
            continue
        counts["directories"] += 1
        for path in folder.rglob("*"):
            if path.is_symlink() or not path.is_file():
                continue
            counts["files"] += 1
            try:
                inspect(path, counts, dates)
            except (OSError, ValueError, OverflowError, TypeError):
                counts["unreadable"] += 1
    for name, count in sorted(counts.items()):
        print(name, count)
    if dates:
        print("dates_found", len(dates), "first", min(dates), "last", max(dates))


if __name__ == "__main__":
    main()
