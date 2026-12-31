# Reading the evidence

[Main finding](../../README.md) · [Repeat the pixel test](../../docs/verify-pixel.md) · [Both products](../../docs/four-tests.md)

These are selected browser observations from December 31, 2026, transcribed after comparison in memory. They are not raw requests. A blank means unmeasured or inapplicable. Durations are rounded to milliseconds.

## The image requests

* [images.csv](images.csv) contains six **completed** network requests to `s-cdn.anthropic.com/images/<number>.gif`. The page column is the decoded `u` parameter without the constant `https://claude.ai` prefix. The title is `t`. The account alias replaces `ui`. I compared it with `usr.id` on the first-party `claude.ai/api/v2/rum` stream. C1–C3 also matched the account on each conversation's Incognito first-token report and creation event.
* C1–C3 are the first image observed on three direct Incognito page loads. The browser received the response before any input in all three. The matching keys were the same across these tabs and the C4 ordinary reload. Their startup buffers had gaps, so this is evidence of presence only. C4 used a separate ordinary page. The measured C4 reload had no gap. No claim is made about the total number of images on every page.
* [controls.csv](controls.csv) covers the additional no-input test in one tab. C5a and C5b had the same account value. U1 and U2 are labels scoped to **two rounds on one account**. The [Sift comparison](../../docs/claude-sift.md) calls the C5 value ACCOUNT_A. I discarded the earlier values before C5. I did not compare across rounds. The button changed the page URL. No image appeared during the 20.774 seconds before reload. The empty private reload began at 11:50:22.770 UTC and had no capture gap. The ordinary row gives a minimum observation window. The page stayed open until the switch.
* Request and response times are relative to the start of the respective reload. The earlier "before" columns measure the lead of the **response** over the start of filling the test box or clicking Send. They use the local automation clock and Chrome network timestamps. No text was entered in C4 or C5.
* Each listed request had a remote address, a 200 status, a GIF content type, no disk cache or service worker indication, and a Chrome loading-finished event with nonzero transferred bytes. Transfer sizes include protocol overhead and can vary. Only C5b has a measured body length and dimensions. I read its GIF header locally. No raw pixel URL, cookies or account IDs are published.
* [tls.json](tls.json) is a separate public DNS and certificate check. Its subject and issuer match the browser connection metadata. The certificate fingerprint belongs to that separate check. The positive response documents the receiving endpoint, not downstream storage or use.

## The six chats

[turns.csv](turns.csv) covers three private sends per product. G stands for ChatGPT Business and C for Claude Team. Each observation starts before filling the composer and ends 40 seconds after starting the exit click. I counted decoded rows on the two selected analytics endpoints per service. The normal chat submission was the positive control. Reversed replies were confirmed in the interface. A hit means a literal case-insensitive marker, topic or reversed marker. Per-window coverage excludes other endpoints and any transformed content.

[exit.csv](exit.csv) counts events with the test conversation ID by batch posted after starting the exit action. The `exit_identity_rows` count in turns.csv also requires an email, RUM user ID or product property account ID. The first two exits had visual checks but no recorded completion time. Some reports had already been generated before exit. No claim about backend deletion follows from this comparison.

[fresh.csv](fresh.csv) records the separate 60-second windows starting at 11:48:03.077 UTC after loading clean standard composers. I compared all six chat references with these decoded batches. Earlier page startup or reload gaps and missing bodies are outside those windows. Negative results cover only the named streams.

| Label | First-party POST endpoint |
|---|---|
| registration | `chatgpt.com/ces/v1/rgstr` |
| diagnostics | `chatgpt.com/ces/v1/telemetry/intake` |
| rum | `claude.ai/api/v2/rum` |
| product | `claude.ai/api/event_logging/v2/batch` |

The scripts verify the arithmetic and row relationships. Repeating the browser test is necessary to verify original values and responses.
