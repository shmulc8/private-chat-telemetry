# Repeat the private chat tests

[Read the nine excerpts](../evidence/requests/README.md) · [Manual checks](../docs/reproduce.md) · [Empty-page comparison](../docs/verify-pixel.md)

## Check the published requests offline

From the repository root use `python3 -B checks/requests.py`. No account or network needed. Read [the data dictionary](../evidence/requests/README.md) to follow the field names and transport results. The older HAR checker below answers different questions.

## Collect a fresh comparison

Chrome DevTools works without installing anything. Use one blank test tab per product. Start Network recording with Preserve log. Filter on the paths in [the JSON](../evidence/requests/excerpts.json). Compare the actual fields in the decoded batches before redacting, including the loader or document for each page. If binary bodies are unavailable, the optional helper below can decode those that Chrome exposes.

**Privacy.** Use a dedicated account. This test allows ordinary network delivery, including a possible disclosure of your account ID and Incognito URL to Sift. It creates private chats that the services may retain. The optional tool never types, sends or changes settings. It opens a fresh browser for you to operate. Keep outputs local and check them before sharing. The timing values and request sizes may be identifying.

[The portable recorder](capture.py) is a Python implementation of the browser-side filtering and redaction used in the repeat. The actual run used a tab-scoped CDP observer in an existing Chrome session. This standalone adapter uses Playwright Chromium. Its selectors and response handling were checked offline with synthetic input and a replay of the published fields. It has not been tested end to end with a signed-in account. It doesn't attach to an existing profile.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright
.venv/bin/python -m playwright install chromium
.venv/bin/python -B experiments/capture.py claude
.venv/bin/python -B experiments/capture.py chatgpt
```

1. Sign in manually, open a blank composer in the original tab and press Enter **in the terminal** to start observing. Note browser and build, plan, region and cookie choices separately. Use only the synthetic prompts in [the request guide](../evidence/requests/README.md#what-i-did).
2. **Claude** — Reload the ordinary blank composer. Allow a monitoring batch to finish. Click Use incognito, wait at least 20 seconds, reload the same empty page and wait again. Compare the GET query and the RUM user ID within **each** load. A match in another tab or another load doesn't count. Require an uncached completed 200 response, remote address, positive transfer, GIF MIME type and parsed dimensions. Stop here if testing only the image.
3. **ChatGPT** — Enable Temporary Chat. Confirm the mode in the UI before typing. For either product send one test message, wait for the reply, then send the second in that same private conversation. After both replies, exit without saving. Allow at least a minute for batches. Press Enter in the terminal to finish. The optional tool closes its test browser.
4. Read the redacted JSON on stdout. Compare the two finish events, exchange IDs and diagnostics on ChatGPT. For Claude compare the send property lists with creation and first-token records. Use the [matching guide](../evidence/requests/README.md#follow-the-account-and-conversation-through-the-json). Labels, counts, times and batch boundaries will vary. A failed request following 202 and a completed request are different outcomes.

The recorder numbers loads in observation order. It selects known paths and fields, omits arbitrary URLs and rejects unrecognized Claude property names. `skipped` counts parse or schema failures and unavailable image bodies. Ignored routes and missing browser events aren't counted. A nonzero count, missing reference, pending response or absent expected record makes the corresponding comparison inconclusive. Never treat an absent field in a projection as evidence of absence in the full event. For Claude, consult the complete top-level property name list.

## Check a local HAR

This folder contains a small Python standard-library checker for a HAR exported from your own controlled synthetic browser test. It makes no network requests and prints aggregate counts only. It reports what the browser prepared and which responses or failures the export preserved.

### Check the Sift result

[Repeat the two-turn comparison](../evidence/sift-multiturn/README.md#how-to-repeat) to check the fingerprint fields and compare an active Incognito chat with an empty page at the same URL.

See the [browser procedure](../docs/verify-pixel.md). In a HAR from one test account, `sift_incognito_ui_matching_rum_usr_id_http_200_gif` counts distinct qualifying image URLs with a single `ui` equal to a user ID from a successful Claude RUM POST. It accepts both `?incognito` and `?incognito=true` on the exact Claude new-chat page. The counter requires HTTP 200 and GIF MIME. A blocked attempt is counted separately. This is a consistency check on the available HAR fields. Verify cache status, network transfer, image dimensions and the receiving host in Chrome.

### Run the HAR checker from this directory

```sh
python3 analyzer.py /path/to/your-local-synthetic-test.har
python3 -m unittest -v test_analyzer.py
```

The checker accepts ordinary HAR `log.entries` records. It reads JSON, JSON-lines, gzip and zlib request bodies, including base64-encoded `postData`. It never prints a request URL, email address, UUID, title, prompt, file name or event body.

The output includes counts for Sift image beacons, Claude RUM, ChatGPT registration and diagnostic streams, direct-intake attempts, HTTP response classes and blocked or unknown outcomes. It also reports exact tuple matches between a private-chat reference event and a candidate monitoring event. A match is evidence in the supplied HAR. It is not proof of server-side receipt, forwarding, storage, retention or user access.

For Sift, the checker reports whether an image query had title, identity or an Incognito URL marker. It does not print those values. An image URL can carry data in its query even though the request has no POST body.

The outcome `http_2xx_then_aborted` preserves both a successful status and an abort. A HAR block marker gives `blocked`, while other transport errors give `failed`. `unknown` means there is no usable HTTP status. `http_response` means a non-2xx status was recorded. `http_2xx` means a 2xx response was recorded. A successful response shows an endpoint responded. It does not prove downstream delivery.

## Safe handling

Use a dedicated test account and synthetic prompts. Keep HAR files outside a public repository. Remove cookies, authorization headers, raw URLs, query values and request bodies before sharing a result. The included fixtures use synthetic UUIDs and synthetic payloads. They are not production captures, even where a known vendor hostname is needed to test host matching.

The analyzer has no HTTP client. The optional [live helper](blocked_routes.py) is separate and requires an explicit flag. Read [the protocol](../docs/reproduce.md) first. The route and field names reflect the measurements in this research and can change with a new client build.

## What qualifies as a match?

For ChatGPT the registration and monitoring records must contain the same user, conversation and submitted message IDs and both must declare the chat Temporary. For Claude compare the full account, organization and conversation tuple from the Incognito creation event with one explicit Incognito monitoring event. The Sift comparison looks for the exact Claude user field from first-party RUM anywhere in the same HAR. An equal value in a different tab can therefore match. The analyzer never exposes the value itself.

The counters depend on the exported fields. A missing body, lost event, masked ID or changed format can prevent a match. Some browsers omit compressed binary requests entirely. Compressed body decoding is capped at 16 MiB per request. Use only your own small synthetic exports. Avoid sharing HARs, even sanitized ones.

## Reconstruct a private timeline

Run from the repository root. The first command uses only the public tables. The second accepts one or more nonoverlapping local HARs from your own synthetic trial.

```sh
python3 -B experiments/score_timing.py
python3 -B experiments/extract_timing.py /private/path/A.har /private/path/B.har
```

The [prospective protocol](../evidence/interleaved/timing-plan.md) defines the two events and arithmetic. The local extractor only looks at those two HTTPS monitoring paths. It returns estimated sends relative to the earliest estimate, conversation and account labels, and recorded response outcomes. The labels are meaningful within one invocation. Combine tabs in one invocation. Overlapping files will count a record twice. The output omits absolute dates and URLs, but relative times may still identify activity. Keep it private.

If a HAR drops a request entirely, the extractor has no way to detect the omission. Check totals against your own click log. Missing bodies or incomplete fields produce an inconclusive result. This is a new parser for independent repeats, tested on fixtures. The published measurements came from live browser network events. In particular, the older aggregate check above matches finish-event message IDs and can miss multi-turn joins. See [the follow-up](../docs/interleaved.md#what-i-checked-after-scoring).
