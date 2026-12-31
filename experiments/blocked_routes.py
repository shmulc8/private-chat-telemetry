"""Optional interactive replication in an isolated Chromium profile.

No sign-in automation, prompts, profile imports, HAR exports or external URLs in
output. Run with --help before using a dedicated synthetic test account.
"""

import argparse
import asyncio
from collections import Counter
from urllib.parse import urlsplit, parse_qs

from analyzer import _body, _field, _real_identifier, _single_query, _sift_incognito_flag

SDK = "https://s-cdn.anthropic.com/js/s-122.js"
SIFT = "s-cdn.anthropic.com"
VENDOR_SUFFIXES = (
    "datadoghq.com",
    "datadoghq.eu",
    "ddog-gov.com",
    "sift.com",
    "siftscience.com",
    "hexagon-cdn.com",
    "hexagon-analytics.com",
)


def decision(url, method, status, resource=""):
    """Only the exact static script is allowed on the first-party Sift alias."""
    u = urlsplit(url)
    host = (u.hostname or "").lower().rstrip(".")
    if host == SIFT:
        if url == SDK and method == "GET" and resource == "script":
            return "sdk"
        return "sift" if u.path.startswith("/images/") else "deny"
    if host.endswith(VENDOR_SUFFIXES):
        return "direct" if u.path == "/api/v2/rum" else "deny"
    if (
        host == "claude.ai"
        and u.scheme == "https"
        and method == "POST"
        and u.path == "/api/v2/rum"
        and "dd-request-id" in parse_qs(u.query)
    ):
        return "simulate" if status else "monitor"
    return "pass"


class Trial:
    def __init__(self):
        self.status = 0
        self.counts = Counter()
        self.users = set()
        self.images = []

    def image(self, url):
        q = parse_qs(urlsplit(url).query, keep_blank_values=True)
        mode = _sift_incognito_flag(_single_query(q, "u") or "") is True
        ui = _single_query(q, "ui") or ""
        title = _single_query(q, "t")
        self.images.append((ui, mode))
        return dict(
            generic_title=title == "Claude",
            incognito_url=mode,
            has_user=bool(ui),
        )

    def monitor(self, data, direct):
        import base64

        rows = _body({"postData": {"encoding": "base64", "text": base64.b64encode(data).decode()}})
        marked = linked = 0
        for row in rows:
            uid = _field(row, "usr.id")
            if not direct and _real_identifier(uid):
                self.users.add(uid)
            org = _field(row, "usr.organization_id")
            cid = (
                _field(row, "context.conversation_uuid")
                or _field(row, "context.chat.conversation_uuid")
                or _field(row, "context.conversation_id")
            )
            if all(_real_identifier(x) for x in (uid, org, cid)):
                linked += 1
                if any(
                    _field(row, field) is True
                    for field in ("context.is_incognito", "context.chat.is_incognito")
                ):
                    marked += 1
        return dict(records=len(rows), with_three_ids=linked, also_incognito=marked)

    async def handle(self, route):
        r = route.request
        try:
            kind = decision(r.url, r.method, self.status, r.resource_type)
        except Exception:
            return await route.abort("blockedbyclient")
        if kind in ("sift", "direct", "deny"):
            # Block before decoding. Never retry or continue a blocked route.
            await route.abort("blockedbyclient")
            self.counts[kind] += 1
            try:
                if kind == "sift":
                    print("Blocked Sift image", self.image(r.url), flush=True)
                elif kind == "direct":
                    print(
                        "Blocked direct RUM",
                        self.monitor(r.post_data_buffer or b"", True),
                        flush=True,
                    )
                else:
                    print("Blocked other vendor request", flush=True)
            except Exception:
                print("Blocked but unreadable", flush=True)
            return
        if kind == "sdk":
            headers = r.headers
            if headers.get("referer", "") not in ("", "https://claude.ai/"):
                print("Unexpected script referrer. SDK blocked.", flush=True)
                return await route.abort("blockedbyclient")
            self.counts["sdk"] += 1
            print("Static SDK requested", flush=True)
        if kind in ("simulate", "monitor"):
            try:
                details = self.monitor(r.post_data_buffer or b"", False)
            except Exception:
                details = {"unreadable": True}
            if kind == "simulate":
                code = self.status
                await route.fulfill(
                    status=code,
                    headers={"Cache-Control": "no-store", "Content-Length": "0"},
                    body=b"",
                )
                print("Locally simulated", code, details, flush=True)
                return
            print("Ordinary first-party RUM", details, flush=True)
        await route.continue_()

    def summary(self):
        return dict(
            self.counts,
            matched_images=sum(uid in self.users for uid, _ in self.images),
            matched_incognito_images=sum(uid in self.users and mode for uid, mode in self.images),
        )


async def run():
    from playwright.async_api import async_playwright

    trial = Trial()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(service_workers="block")
        await context.route("**/*", trial.handle)
        page = await context.new_page()
        try:
            await page.goto("https://claude.ai/new", wait_until="domcontentloaded")
            print("Use the isolated window manually. The known direct destinations are blocked.")
            print("Enter 403 or 503 before a manual reload, 0 for normal proxy, q to close.")
            while True:
                cmd = (await asyncio.to_thread(input, "> ")).strip()
                if cmd == "q":
                    break
                if cmd in ("0", "403", "503"):
                    trial.status = int(cmd)
                    print("First-party monitoring simulation:", trial.status or "off")
                print(trial.summary())
        finally:
            await context.close()
            await browser.close()
            print(trial.summary())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Open Claude in a new, temporary browser profile"
    )
    if not parser.parse_args().live:
        parser.print_help()
    else:
        try:
            asyncio.run(run())
        except (KeyboardInterrupt, EOFError):
            pass
        except Exception:
            raise SystemExit(
                "Trial stopped. Check Playwright and Chromium installation. Treat results as incomplete."
            ) from None
