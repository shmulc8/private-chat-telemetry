# Repeat the experiments

For the Sift finding, see [Check the image request yourself](verify-pixel.md). No message is needed. The experiments below cover the larger comparison.

[Story](../README.md) · [Field map](measurements.md) · [Data dictionary](../evidence/README.md)

## Start with the latest capture

The [nine redacted excerpts](../evidence/requests/README.md) come from a separate ordinary-delivery test. To repeat it, use the [manual procedure or optional recorder](../experiments/README.md#collect-a-fresh-comparison).

## Start without an account

From the repository root, run these with Python 3.10 or newer.

```sh
python3 -B verify.py
python3 -B experiments/demo.py
```

The first command checks the aggregate tables, parser, route controls and timeline. The second shows a small fabricated capture with a blocked vendor request and a first-party response. The demo is a parser test. No original HAR is distributed.

For an independent check of the **client code**, see [the pinned assets](../checks/README.md). These checks are separate from the live procedure.

## Before any live test

Use a test account you control with the correct plan, an empty workspace and a fresh browser profile. Use only synthetic data. Sending a prompt creates a record. Standard chats will appear in history. The providers can retain private chats. Use of a private mode does not turn off the application's network requests.

The original measurements used Chrome DevTools Protocol events on isolated tabs in one signed-in Chrome profile. We matched the network request ID to the response or failure, read available request body bytes and decoded JSON, newline-delimited JSON, gzip or zlib as appropriate. We also checked outgoing WebSocket frames for test markers where available. We kept counts and field comparisons. We did not export signed-in traces. No test changed another user's session.

For manual inspection, open DevTools **Network** before navigation, turn on **Preserve log**, include all request types, and note the browser version, workspace plan, conversation mode, consent settings, loaded script names and precise time of each action. Distinguish event timestamps from the time the browser flushed a batch. If you need an offline copy, use a HAR containing only a synthetic test from an isolated profile. The published [redacted request excerpts](../evidence/requests/README.md) show a safer alternative. They preserve route, selected field names, alias equality, encoding, status and transfer outcomes without retaining authenticated URLs, cookies or raw bodies. Keep raw captures outside the repository even if Chrome calls them sanitized. See [the analyzer](../experiments/README.md). Missing compressed bodies or a missing blocked request mean **unknown**. Inspect the browser directly if the export lost them. Never share the trace.

## New multi-turn tests

Start with the [time and grouping protocol](interleaved.md) and [private draft controls](drafts.md). Use the [scoring script](../experiments/score_timing.py) for the saved data and [local extractor](../experiments/README.md#reconstruct-a-private-timeline) for your own captures. The original single-turn comparison follows.

## A. Four sends per service and seven controls

The original automation requested a 38 ms delay between keypresses. A manual repeat can check fields and direction of effects. It won't reproduce the clock offsets exactly.

1. Start a fresh tab per run. Begin recording before the measured reload. Allow startup activity to settle. Use **Temporary Chat** on ChatGPT Business or **Incognito** on Claude Team. Verify the indicator before entering any text.
2. Use this exact 52-character ASCII text in every send, without a newline.

   ```text
   For test CedarTrail72Q reply with only OK. No tools.
   ```

3. Run standard typed, private pasted, private typed and standard pasted in that order on each service. For typed runs use sequential keys. For paste use the clipboard shortcut once. Record input start and end, click Send and note the click start. Confirm that an answer actually arrived. Observe each window through at least 75 seconds after reload. The original analysis excluded the first 250 ms of transition traffic. [Exact timings](../evidence/matched/actions.csv)
4. On each service run separate standard idle controls of 44 and 75 seconds. In a fresh standard chat type 54 synthetic characters, clear them near 22.4 seconds after reload, and stop near 37.5 seconds. Repeat on Claude with an explicit focus click, clear near 35.2 seconds and observe through 113.4 seconds. Do not send. Keep this draft distinct from the submitted prompt.
5. Use the URL and submission IDs as controls. Set the requests carrying the chat text aside. Compare the fields in [the measurement guide](measurements.md) on the remaining streams. Score an observed send using the actual submission event. Compare with the recorded click log only after classifying. Missing typing reports are not zero counts. Use [events.csv](../evidence/matched/events.csv) as the output schema. The final two columns belong to a separate functional request.

An independent repeat should include additional randomized trials and specify the rules in advance. The original eight trials were exploratory.

## B. Where does the browser send a report?

For the ordinary destination comparison use a fresh private and standard chat on each plan with the same synthetic prompt and 90-second windows. Inventory hostname, path, method, redirects and request outcome. Check full hosts before grouping by parent domain. Count HTTP requests separately from records per batch. Include images and WebSockets. A domain match cannot tell you who runs every backend system. An unmodified baseline can make real third-party requests. Use the blocked setup below when delivery must be prevented and label the baseline accordingly.

On ChatGPT, compare the `oai.skip_upstream` value **per event** on `/ces/v1/telemetry/intake`. Check for both a matching message ID and a Temporary flag. Separate the registration email from the diagnostic records. HTTP headers and later browser cancellation can both occur. On Claude, compare the creation event with RUM in the same window by exact ID equality. The published [ordinary observations](routing.md) and [failure tests](../evidence/routing/fallback.csv) are distinct.

## C. Blocked Claude experiments

The following optional helper is a new implementation of the local response and blocking rules. We tested its decision logic with synthetic fixtures. The original observations used tab-scoped Chrome DevTools blocks and interception. **We have not run this helper against a signed-in account.** It creates an isolated, nonpersistent Playwright Chromium context, blocks service workers, and installs request routing before navigation. Playwright routing changes cache behavior. It cannot guarantee coverage of new hosts, redirects, browser traffic outside that context or server-side forwarding. Review [the code](../experiments/blocked_routes.py) and [Playwright routing limits](https://playwright.dev/python/docs/api/class-browsercontext#browser-context-route) first. If isolation from every third party is required, use the offline checks only.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright
.venv/bin/python -m playwright install chromium
.venv/bin/python experiments/blocked_routes.py --live
```

Use only the new window. Sign in manually with a dedicated test account. The helper never fills a prompt, initiates a chat or writes a HAR. It allows the service, ordinary application telemetry and the exact static Sift script. It blocks the known direct destinations even when simulation is off. It prints selected counts and presence checks. Its totals span the entire run including sign-in, so take a baseline before each action. Enter an empty line to print the running totals and `q` to close. Keep the browser open until you use `q`. A simulated response is for the local browser only. If the browser refuses sign-in or the expected controls fail, stop. Do not import a session from another profile.

### Sift

1. Retain a block on `s-cdn.anthropic.com/images/*` and the other known vendor destinations. Verify the SDK request and a **blocked** image on an empty standard page. A blocked SDK or missing positive control makes a negative image result inconclusive.
2. In standard mode, enter “For the fictional Moonfern Observatory Q7L4, write one short slogan. No tools.” Observe the actual generated tab title. Reload the titled chat, return to New, reopen from the sidebar, then return to New. Count scripts and images separately.
3. In a second test tab, start at New, turn on Incognito and enter the same prompt with “Pineglass Observatory W8K3”. Confirm the reply and private indicator. Reload twice while the exchange remains visible. If a reload loses the chat, record that difference.
4. In a third tab in the protected context, open the observed Incognito composer URL. Confirm it is empty. Exit Incognito and reload. Separately open the standard synthetic chat directly. [Original action windows](../evidence/routing/sift.csv)
5. Inspect only the blocked request in DevTools. Compare decoded `t`, `u`, `ui`, `uu`, `S`, `rf`, other query values and the referrer against the test title, markers and both conversation IDs. Compare `ui` with `usr.id` from first-party RUM. A request to fetch an SDK doesn't establish a page view. Never paste a beacon URL into a new tab.

### Datadog fallback

1. Use a fresh protected session. Confirm normal first-party monitoring is visible with the proxy simulation off. Send one synthetic Incognito prompt, obtain a reply and keep the same exchange open. Record a creation reference before the first reload.
2. Enter `503` in the helper terminal before a manual reload. It responds locally to matching Claude RUM POSTs with completed, empty 503 responses. Keep the direct block active. Check the destination, retry count and previous status in each request. Compare decoded bodies in memory. Inspect the next batch for `app.rum_intake_fallback` and the event containing the three IDs and Incognito flag.
3. Enter `403` and reload the same page to reset in-page routing state. This simulates a refusal. Distinguish a retry of a previous body from the next new batch. Don't count unload beacons from the previous document as evidence of a fresh trigger.
4. In both cases check that a direct request failed locally before inferring anything about its body. A simulated 403 or 503 is not a response from Anthropic. The helper reports field presence, not exact conversation matches. Use the local parser or a manual comparison to verify equality. Enter `q` with protection still active.

## D. Optional earlier checks

Use two fresh idle reloads per product for the [email comparison](other-leads.md). Look for the known synthetic account email locally and count an event only once regardless of repeated copies. For the separate Temporary file check use the [90-byte fixture](../evidence/early/JuniperLedger57VQ.txt) with distinct draft, message and file markers. The old prompt wording wasn't retained in the public counts. Supply a new synthetic instruction requesting OK and check positive matches on the real application requests before searching analytics. Do not open existing personal conversations for title checks. Use your own synthetic titled controls.
