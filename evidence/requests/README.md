# Nine requests from one repeat test

[Main story](../../README.md) · [Redacted JSON](excerpts.json) · [Offline checker](../../checks/requests.py) · [Repeat with your own browser](../../experiments/README.md)

December 31, 2026 · Chrome on macOS · One ChatGPT Business account and one Claude Team account. The Chrome user agent reported major version 159. These are **selected fields from live requests**. The earlier measurements in [receipt](../receipt/README.md) and [interleaved](../interleaved/) are separate trials.

## Follow the account and conversation through the JSON

The numbers below are zero-based positions in each decoded batch. The excerpts preserve the selected field names and nesting. Expand the JSON to inspect them directly.

| Request | Selected rows | What to compare |
|---|---|---|
| [1 · Ordinary image](excerpts.json#L2-L24) | Query | `ui=cu1`, ordinary URL, generic page title |
| [2 · Ordinary performance batch](excerpts.json#L25-L50) | 0 of 40 | `usr.id=cu1` on that load |
| [3 · Incognito image](excerpts.json#L51-L73) | Query | Same `ui`, URL now includes `?incognito=true` |
| [4 · Incognito performance batch](excerpts.json#L74-L99) | 2 of 41 | `usr.id=cu1` on the Incognito load |
| [5 · Claude timers](excerpts.json#L100-L158) | 11 and 26 of 37 | Same account, organization and conversation. Message indices 0 and 1. |
| [6 · Claude product events](excerpts.json#L159-L323) | 8, 9 and 13 of 25 | Inspect both complete property-name lists for the sends. Only the creation event has `conversation_uuid`. |
| [7 and 8 · ChatGPT timers](excerpts.json#L324-L393) | 2 of 4 and 1 of 3 | Same account and conversation. Distinct request, trace and server message IDs. |
| [9 · ChatGPT registration](excerpts.json#L394-L504) | 19, 21, 34 and 36 of 74 | Each exchange and finish pair carries the email alias. The finish reports explicitly mark the chat temporary. |

**A useful cross-check.** On the follow-up, row 34 has `turnId=gm3` and `serverMetadata.messageId=gm2`. Row 36 uses `gm3`. The diagnostic record in request 8 uses `gm2`. Rows 19 and 21 both use `gm1`. A comparison using only the first turn would miss this distinction.

## What I did

1. I used two fresh tabs in the same signed-in Chrome profile. There was no request blocking, proxy substitution, cache override or forced failure. I left existing consent settings unchanged. I didn't record their values, region, extension configuration or the browser patch version. Results may differ elsewhere.
2. In Claude I loaded a blank ordinary composer. A first control reload had a buffer gap. I repeated it and captured the completed GIF. The ordinary page later had another buffer gap. I matched its image against a completed monitoring request from the same page load. These are positive observations. They do not count all images.
3. I clicked **Use incognito**. I observed no matching image in 20,227 ms from the start of that action. I reloaded the empty Incognito page. Both image responses arrived before typing. I matched each query's `ui` to the full `usr.id` on the same nonempty Chrome loader ID. Each returned a network GIF of 43 body bytes. The private reload, toggle and subsequent message windows reported no buffer gaps. Some outgoing unload requests lacked readable bodies during reloads.
4. I sent the two synthetic messages below in one private conversation per product. Each follow-up came after the first reply. Both products displayed OK twice. I used Exit incognito and New chat without saving. I then collected the queued requests. There was no separate deletion test.

```text
For synthetic test CedarPier48, reply only OK. No tools.
For synthetic test RiverPine52, reply only OK. No tools.
```

## How I reduced the capture

I observed Chrome DevTools Protocol Network events on those tabs. I associated request, response and completion or failure by request ID. I decoded the bodies in memory, selected the listed records and replaced each distinct identifier within its field family with a label. The same underlying value gets the same label within that family in this file. Labels do not carry across studies.

* `load` labels the browser document. Rows are grouped for reading, not sorted by arrival. The letter C is Claude, G is ChatGPT. `cu`, `co`, `cc` denote Claude user, organization and conversation. `gu`, `gc`, `gm`, `gr`, `gt` denote ChatGPT user, conversation, message, request and trace. `email1` replaces the email. These labels can't be reversed to recover the originals.
* `url` is the selected HTTPS endpoint without its query. I replaced the numeric GIF basename. `query` preserves only the decoded `ui`, `u` and `t`. The `u` value is the page URL embedded in the request. `gif` gives body bytes, width and height. `transfer` is Chrome's encoded transfer length. `remote` records the presence of a remote address. `cache` combines browser cache, prefetch and service-worker indications.
* `encoding` describes how I decoded the POST, including JSON lines. `bytes` is the body size before decompression. `count` is the number of decoded records. Each `selected` pair contains an index and the projected fields. I parsed Claude's JSON string `properties` as an object and added `property_keys` with all original top-level property names. Absence from a projection alone cannot establish that a field was missing.
* I omitted headers, cookies, credentials, unrelated records, absolute timestamps, addresses and message content. The selected durations remain. The originals were discarded. I transferred the redacted JSON into this repository and checked its digest against the value computed in memory before export.

## What the check proves

Run `python3 -B checks/requests.py` from the repository root. It checks the fields and joins, including the failed ChatGPT loads after HTTP 202. The registration batch finished. Both Claude images and the selected Claude POSTs finished. A response proves nothing about later storage or forwarding.

The SHA-256 of the compact JSON in original key order, with no trailing newline, is `3b7959dd66ca993ab06385df234780ad7de89e0b63b945c5a4ec1097a9c821ac`. This checks for transcription or formatting mistakes in the values. It cannot authenticate the source or prove the original aliases were assigned correctly. For independent evidence, repeat the test on another account and keep the raw traffic local.
