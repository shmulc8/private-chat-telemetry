# A tracking image on an empty Incognito page

For the later live comparison, see [Sift fingerprints in standard and Incognito chats](claude-sift.md).

This page covers the earlier blocked tests with `?incognito`. The [new capture](../evidence/requests/README.md) used the URL produced by the Incognito button, ending in `?incognito=true`. See the [live response test](verify-pixel.md) and [redacted network observations](../evidence/receipt/README.md) for the follow-up with ordinary delivery enabled.

[Story](../README.md) · [Redacted ledger](../evidence/routing/sift.csv) · [Repeat the test](reproduce.md)

The original [destination count](../evidence/routing/destinations.csv) had two requests to `s-cdn.anthropic.com` in each Claude window. They were easy to miss among the static assets. We had no query strings left from that test. We repeated it with the images blocked.

Of eight observed tracking images, five had `u=https://claude.ai/new`. The other three had `u=https://claude.ai/new?incognito`. All eight had `t=Claude`, 78 query parameters, and the same nonempty `ui`, `uu` and `S` values. The user field `ui` matched the Claude account ID. That link is what makes the URL interesting.

Neither conversation UUID nor either distinctive prompt marker was present. We couldn't reproduce a title disclosure. The standard document title changed to “Moonfern Observatory slogan - Claude”. We saw the script load on the titled page but no tracking image there. Incognito showed only “Claude” after the reply. That condition tests a mode signal, not the handling of an arbitrary secret title.

## The older Desktop evidence

[David Bellamy](https://github.com/DavidBellamy/claude-sift-beacon-evidence) published two macOS Chromium cache artifacts. Both matched his published hashes. The September 11 entry contained a readable health-related title in a URL-encoded query, a chat UUID in the URL, UUID-shaped identity values, HTTP 200 metadata and a GIF body. We counted 79 nonempty parameter names including routing and identity fields. The entry reported SDK 121. We couldn't establish the account plan or an explicit Incognito marker from it. We don't redistribute the query or its identifiers.

The November script entry and the December versioned web SDK were both 58,420 bytes decompressed. Only one byte differed, a literal `sri` value of 0 versus 1. That comparison does not identify the code that ran in September. The two cache artifacts had certificates naming Sift Science, Inc. with the Anthropic hostname in the alternative names. On December 31 the CNAME pointed to `b-0.hexagon-cdn.com`. [Anthropic lists Sift](https://trust.anthropic.com/subprocessors) for fraud and abuse detection.

## Desktop and web are separate observations

These measurements came from a signed-in Claude Team workspace, with one new standard conversation and one new Incognito conversation. No attachment, real client name or sensitive test topic was necessary. The real account identifiers appeared automatically. A standard conversation remains in the workspace history.

## What we measured

1. In each test tab we started on Claude's plain-text robots file. Before opening the app we applied a browser-level URL block to the Sift images path, other known Sift destinations and direct Datadog intakes. A second interception rule covered non-document requests to `s-cdn.anthropic.com`. We allowed the exact static SDK asset `/js/s-122.js` with no query and only an origin-level referrer. We kept protection active through tab close.
2. We captured outgoing requests, matched Chrome's network events by request ID and separated script downloads from images. Each observed image targeted `s-cdn.anthropic.com/images/<number>.gif`. Every one had a browser loading failure with reason `inspector`, no HTTP response and no observed request-extra-info event. The HTTP codes in the CSV apply to the **script only**. Blocking a script outright would remove the behavior under test.
3. We inspected the decoded page URL, title, query values, available body and referrer. We checked both distinctive markers, the generated title words, the standard chat UUID from the displayed URL and the Incognito UUID from first-party monitoring data for that chat. The HTTP referrer on the blocked requests was the Claude origin. The Incognito flag appeared inside the embedded page URL in the query field `u`. The separate `rf` parameter was absent.
4. We compared the nonempty `ui` value with `usr.id` on Claude Team monitoring events in each tab. We compared `uu` and `S` by exact equality across images without inferring how long they persist or what they identify across devices. No raw identifiers, screenshots, authentication data or full beacon URLs are published.

## Controls

The standard prompt asked for a slogan for the fictional Moonfern Observatory Q7L4. The Incognito prompt used Pineglass Observatory W8K3. Both received replies. Tab A tested initial submission, reload and sidebar navigation. Tab B tested the Incognito toggle, a single submission and two hard reloads of that same exchange. Tab C loaded the same Incognito route in an empty tab and showed a blank Incognito composer. After exiting and reloading, it showed a blank standard composer. Finally we opened the titled standard conversation directly in C.

Tab A's event buffer reported three gaps during setup and the initial idle period, the last at 58,074 ms before drafting at 73,709 ms. Its two preliminary navigation attempts are excluded. The request block was in place before those attempts. The recorded standard home image is a positive observation. We cannot count all requests during the gaps. No further gaps were reported during the action windows or anywhere in tabs B and C. The three Incognito images are two reloads of one exchange plus an empty-page control. They are not three independent users or submissions.

## Reading the CSV

Times are milliseconds from each tab's own instrumentation baseline. An action window ends at the next row for that tab. Blank image columns mean no Sift image was observed in that window. The two `end` rows for A and B and the final C row mark the observation cutoffs before tab closure. The title and page path are decoded, with the constant origin `https://claude.ai` omitted from the path. A match means exact equality in memory before redaction. The ledger is a transcription of observations, not an authenticated packet trace. Run `python3 -B checks/sift.py` offline to check its structure and counts. It cannot recover omitted values or independently authenticate browser behavior.

## Source context

The browser loaded [Claude's integration](https://assets-proxy.anthropic.com/claude-ai/v2/assets/v1/shared-l-p-m-w-14-BmVUI1p1.js), [configuration](https://assets-proxy.anthropic.com/claude-ai/v2/assets/v1/shared-l-p-m-w-8-DIDYPf7-.js) and [Sift version 122](https://s-cdn.anthropic.com/js/s-122.js). Claude supplies a user ID and configures query-parameter redaction. Its page-view predicate checks whether the current route's title carries user content. The observed behavior is consistent with suppression of page views on titled conversations. This test does not establish which branch executed, whether every client behaves this way, or what happens on other routes.

For a repeat measurement use a dedicated test account, synthetic topics and a verified pre-delivery image block. Check the generic composer first as a positive control and distinguish an in-app toggle from a hard reload. Keep URLs and HARs private. An unredacted image URL can contain account, session and device data.
