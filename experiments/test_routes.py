import unittest
import contextlib
import io
from types import SimpleNamespace
from unittest.mock import AsyncMock
from blocked_routes import SDK, Trial, decision

RUM = "https://claude.ai/api/v2/rum?dd-request-id=sample"
DIRECT = "https://browser-intake-us5-datadoghq.com/api/v2/rum"
SIFT = (
    "https://s-cdn.anthropic.com/images/12.gif?u=https%3A%2F%2Fclaude.ai%2Fnew%3Fincognito&t=Claude"
)
SIFT_TRUE = SIFT.replace("%3Fincognito", "%3Fincognito%3Dtrue")


class RouteTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        capture = contextlib.redirect_stdout(io.StringIO())
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)

    def test_selectivity(self):
        self.assertEqual(decision(SDK, "GET", 503, "script"), "sdk")
        self.assertEqual(decision(SDK + "?extra=1", "GET", 0, "script"), "deny")
        self.assertEqual(decision("https://claude.ai/new", "GET", 503), "pass")
        self.assertEqual(decision(RUM, "POST", 0), "monitor")
        self.assertEqual(decision(RUM, "POST", 403), "simulate")
        self.assertEqual(decision(RUM.split("?")[0], "POST", 503), "pass")
        self.assertEqual(decision(DIRECT, "POST", 403), "direct")

    async def test_block_even_if_body_unreadable(self):
        for url in (DIRECT, SIFT, SIFT_TRUE):
            route = AsyncMock()
            route.request = SimpleNamespace(
                url=url,
                method="GET" if url == SIFT else "POST",
                resource_type="image",
                post_data_buffer=b"broken",
            )
            await Trial().handle(route)
            route.abort.assert_awaited_once_with("blockedbyclient")
            route.continue_.assert_not_called()
            route.fulfill.assert_not_called()

    def test_image_mode_accepts_both_incognito_forms(self):
        trial = Trial()
        self.assertTrue(trial.image(SIFT)["incognito_url"])
        self.assertTrue(trial.image(SIFT_TRUE)["incognito_url"])
        self.assertFalse(trial.image(SIFT_TRUE.replace("incognito%3Dtrue", "incognito%3Dfalse"))["incognito_url"])

    async def test_local_errors_never_sent(self):
        for code in (403, 503):
            route = AsyncMock()
            route.request = SimpleNamespace(
                url=RUM,
                method="POST",
                resource_type="fetch",
                post_data_buffer=b'{"usr":{"id":"user-1234567"}}',
            )
            trial = Trial()
            trial.status = code
            await trial.handle(route)
            route.continue_.assert_not_called()
            self.assertEqual(route.fulfill.await_args.kwargs["status"], code)
            self.assertEqual(route.fulfill.await_args.kwargs["body"], b"")
            trial.image(SIFT + "&ui=user-1234567")
            self.assertEqual(trial.summary()["matched_incognito_images"], 1)
