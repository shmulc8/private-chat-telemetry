# ChatGPT and Claude send identifying analytics in private mode

*Shmulik Cohen · December 31, 2026 · ChatGPT Business and Claude Team in Chrome*

## 1. ChatGPT included my email in Temporary Chat analytics

One ChatGPT Business analytics event contained **my email address, message ID, conversation ID and `isTemporary: true`**. In two separate tests, 17 analytics records per test paired my email with the Temporary Chat ID. Those batches went to ChatGPT’s own domain.

[Inspect the event](evidence/requests/excerpts.json#L427-L449) · [Check both counts](docs/measurements.md#how-many-records-identified-a-turn)

## 2. Claude sent Sift my account ID and browser fingerprints in Incognito

When I reloaded a Claude Team Incognito chat after two replies, Claude sent Sift, a fraud detection company, **my account ID and the Incognito URL**. The request carried the same canvas, audio and GPU fingerprints I saw in standard mode.

I saw the same identifiers before I typed a word. At the same URL, the empty page and the active chat matched on **76 of 78 fields**. I found no prompt or reply markers, chat title or conversation ID in the Sift requests.

[What Sift received](docs/claude-sift.md) · [Five requests and all 78 fields](evidence/sift-multiturn/README.md) · [Check without sending a message](docs/verify-pixel.md)

## 3. Claude reported typing activity on a draft I erased and never sent

I typed 53 characters in Claude Incognito, selected everything and pressed Backspace. The box was empty. **About 14 seconds later**, Claude sent a report with my account ID, organization ID and a count of 54 keydowns. I found no individual key names or draft text in that report.

[Inspect the typing reports](evidence/interleaved/draft-records.csv) · [See the typing and deletion tests](docs/drafts.md)

## Four other findings

| What I found | Evidence |
|---|---|
| Across two idle page reloads, ChatGPT Business included my email in **400 of 402** registration events. | [Compare ChatGPT, Claude and Gemini](evidence/early/counts.csv) |
| When I simulated failures at Claude’s monitoring endpoint, the browser tried to send identifiable Incognito records directly to Datadog. I blocked delivery. | [Fallback test](docs/routing.md#two-failures-in-one-new-incognito-chat) |
| Performance reports alone let me group all eight test messages by private chat across both services and estimate when I clicked Send. | [Timeline](timeline/private-turns.svg) · [Click log comparison](docs/interleaved.md) |
| In a ChatGPT Temporary Chat, ten analytics events paired my email with the ID of a file I uploaded. I found no filename or file contents in the analytics I checked. | [Upload test](docs/other-leads.md#the-file-had-a-number-too) |

## What was already known?

[Oliveira and colleagues](https://suarez-tangil.networks.imdea.org/papers/2027pets-leakylm.pdf#page=8) documented private chat IDs alongside user IDs. [David Bellamy](https://github.com/DavidBellamy/claude-sift-beacon-evidence) found a conversation title in a Claude Desktop cache. I tested the web clients on one workplace account each and [compared the fields across requests](evidence/requests/README.md).

## Check my work

The [nine redacted requests](evidence/requests/excerpts.json) came from a separate run with ordinary delivery. ChatGPT’s email batch completed. Its two timing requests returned HTTP 202 before Chrome reported a loading failure. I couldn’t verify who can query the records or how long they’re kept.

In [1,023 analytics records from six other messages](docs/four-tests.md#4-could-i-read-the-subject-of-the-conversation), I found none of the synthetic topics or text markers I searched for.

Run `python3 -B verify.py` offline with Python 3.10+ to check the records and calculations. Independent verification requires a fresh capture.

[Repeat the tests](experiments/README.md) · [Full investigation](docs/timeline.md) · [Evidence index](evidence/README.md) · [Company policies and prior work](docs/sources.md)

I used Codex for browser automation, local comparisons and repository preparation.
