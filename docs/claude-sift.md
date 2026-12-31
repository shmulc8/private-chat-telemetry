# Claude sent Sift the same account ID and browser fingerprints in both modes

[Main story](../README.md) · [Five live images](../evidence/sift-multiturn/README.md) · [Earlier request excerpts](../evidence/requests/README.md)

*Shmulik Cohen · December 31, 2026 · Claude Team in Chrome on macOS*

I wanted to know if Sift could tell what I was talking about. I sent two messages in a standard chat and two in Incognito, with different made-up names in each. I asked Claude to reverse a word in each reply so I could search for the answer separately from the prompt.

**I saw no Sift requests while I typed, sent the messages or waited for the replies.** What mattered was which page I reloaded.

| What I did | What I saw at Sift’s endpoint |
|---|---|
| Reloaded the empty standard composer | Image with my account ID and `/new` |
| Reloaded the titled standard chat | SDK script only |
| Returned to New | Image with my account ID and `/new` |
| Reloaded the empty Incognito composer | Image with my account ID and `/new?incognito=true` |
| Reloaded the Incognito conversation | Image with my account ID and `/new?incognito`. Both replies were still visible after reload. |
| Exited and opened the same URL with an empty composer | Image with the same account ID and `/new?incognito` |

The active and empty Incognito requests matched on **76 of 78 query fields**. Only a random number (`r`) and a timing measurement (`pf`) changed. The URL told Sift I had Incognito open. From that request alone, I couldn't tell if I'd sent a message.

## What stayed the same across modes

The five images included two from standard pages and three from Incognito pages. All five carried the same account ID (`ui`), cookie-backed identifier (`uu`) and session field (`S`). I compared `ui` with the account ID in Claude’s own performance reports. The values matched. The session field can be derived from the cookie ID.

The same five requests also carried matching **canvas, WebGL graphics, audio and math fingerprints**. The [SDK](https://s-cdn.anthropic.com/js/s-122.js) draws its own canvas and renders synthetic audio locally. Those readings don’t imply a screenshot or microphone recording. Chrome’s browser-private signal (`inc`) stayed false. Claude’s Incognito flag was visible in the page URL (`u`).

All five requests got a fresh HTTP 200 response with a 43-byte, 1 × 1 GIF. None contained my synthetic prompt or reply markers, the generated standard title, either chat UUID or my workspace UUID. The page title was always `Claude`.

[Action windows](../evidence/sift-multiturn/phases.csv) · [Image responses and content checks](../evidence/sift-multiturn/images.csv) · [All 78 fields](../evidence/sift-multiturn/fields.csv) · [Repeat the test](../evidence/sift-multiturn/README.md#how-to-repeat)

## Before I typed a word

In a separate test I opened Claude, clicked **Use incognito** and reloaded the empty page. I never typed a message. The URL in that request ended in `?incognito=true`. I also saw the bare `?incognito` on an empty page, so the spelling alone doesn't distinguish an active conversation.

In the earlier no-input control (C5a and C5b), both requests went to `s-cdn.anthropic.com/images/<number>.gif` in the same tab. Here are three decoded fields, with my account ID replaced by a label.

| Field | Ordinary page | Incognito page |
|---|---|---|
| `ui` | `ACCOUNT_A` | `ACCOUNT_A` |
| `u` | `https://claude.ai/new` | `https://claude.ai/new?incognito=true` |
| `t` | `Claude` | `Claude` |
| Response | HTTP 200 · GIF | HTTP 200 · GIF |

I checked `ui` against `usr.id` in Claude’s own performance reports. They matched exactly on both loads.

The button alone produced no image in the 20 seconds I watched. After I reloaded the page, Chrome sent the request at 636 ms and got the response at 779 ms. I checked the 43-byte GIF. The composer was still empty a minute later.

On three other Incognito page loads, the same kind of request finished **before I entered any text**. [Timing and controls](../evidence/receipt/README.md)

## Why Sift?

I originally counted that hostname as Anthropic traffic. The DNS alias pointed to `b-0.hexagon-cdn.com`, and the certificate named **Sift Science, Inc.** [Anthropic lists Sift](https://trust.anthropic.com/subprocessors) for fraud and abuse detection.

Claude already filters some URL values. The [web client I checked](https://assets-proxy.anthropic.com/claude-ai/v2/assets/v1/shared-l-p-m-w-14-BmVUI1p1.js) passed Sift a list of 41 query parameter names to redact, including `prompt`, `attachment` and `file`. The list omitted `incognito`.

**Why does a fraud detection provider need to know I opened Incognito?**

[David Bellamy’s Claude Desktop research](https://github.com/DavidBellamy/claude-sift-beacon-evidence) led me to this hostname. His sample included a conversation title. I tested the Team web client. I couldn't reproduce the title disclosure in either mode. The response confirms delivery to the endpoint. I can't tell what Sift retained.

## Check the evidence

```sh
python3 -B checks/sift_multiturn.py
python3 -B checks/receipt.py
```

Python 3.10+, no dependencies or network. This checks the redacted tables. To verify the traffic independently, [repeat the empty-page test](verify-pixel.md). A live test can send your real account ID. Keep raw captures private.

I did not observe an equivalent Sift request on ChatGPT Business. [Earlier blocked controls](sift.md) · [Reproduction guide](verify-pixel.md)

## A separate check on my Mac

I also checked four Claude Desktop cache directories on December 31. The [local scan](../evidence/requests/desktop-counts.txt) counted 88,343 files, including index and auxiliary files. It read Chromium Simple Cache keys and looked for the Sift host. It found four matching GIF entries. All four had login page URLs, a nonempty title field, an HTTP 200 marker and the text Sift Science in the same entry. Two had a nonempty `ui` field. I didn't compare those values against my account. The four HTTP dates ranged from October 12 to December 24, 2026.

I found **zero conversation-page beacons** among the surviving entries. I couldn't reproduce Bellamy's title finding on this Mac. Older entries can be evicted. There was one loader key and one key under the versioned script path. These are separate from the four images.

The [optional local check](../checks/desktop_beacons.py) reads only the macOS Claude Desktop cache in the current user's home directory. It prints counts and a date range. It makes no requests, skips symlinks, and doesn't print titles, URL values or identifiers. Run only on your own Mac. It checks known key formats, numeric GIF paths and up to the first MiB following each matching key. Byte markers alone cannot validate a certificate or establish what the provider retained.

```sh
python3 -B checks/desktop_beacons.py --local-mac
```
