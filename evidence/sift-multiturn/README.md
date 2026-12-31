# Claude Team sent the same account and browser fingerprints to Sift in standard and Incognito mode

31 December 2026 · One signed-in Claude Team account · Chrome on macOS · Ordinary network delivery

I sent two synthetic messages in each mode. **No Sift request appeared during drafting, sending or receiving any of the four replies.** Reloading the active Incognito conversation triggered an image request carrying the account ID, Incognito URL and browser fingerprints. Both turns were still visible after the reload. Reloading the titled standard conversation fetched the SDK alone.

The best control was an empty Incognito page at the exact same URL. Its image matched the active chat on **76 of 78 query fields**. Only a random number and a measurement of the time spent collecting signals changed. The URL exposed Incognito mode. The image alone did not tell me whether the user had sent a message.

[Sift finding](../../docs/claude-sift.md) · [Action windows](phases.csv) · [Image responses](images.csv) · [All 78 query keys](fields.csv) · [Offline check](../../checks/sift_multiturn.py)

## What the browser sent

Five GET requests to `s-cdn.anthropic.com/images/<number>.gif` returned HTTP 200. Chrome recorded a remote endpoint, no cache or service-worker hit, and a completed transfer for each. All five bodies were 43-byte, 1×1 GIFs. Other Sift traffic consisted of five script requests. The image transfers in the CSV include network overhead. The initial visits used to open the two tabs preceded instrumentation and are excluded.

| Action | Embedded page in image | Title | Account |
|---|---|---|---|
| Standard composer reload | /new | Claude | A |
| Return from titled standard chat to New | /new | Claude | A |
| Empty Incognito composer reload after UI toggle | /new?incognito=true | Claude | A |
| Reload with both Incognito replies visible afterward | /new?incognito | Claude | A |
| Open the same Incognito URL after exiting, zero turns visible | /new?incognito | Claude | A |

Across all five, 73 of 78 query values were identical. The five that varied were the page URL, a random number, two timings and outer window height. The actual user ID in `ui` matched the account in Claude's own performance events in both tabs. The cookie-backed ID `uu` and session field `S` also matched across all five. The SDK can derive S from uu. I would not count them as two independent persistent identities.

| Same across all five images | Keys | Observed form |
|---|---|---|
| Canvas, WebGL video card and math results | cf, fvch, fmf | 32 hexadecimal characters each |
| Offline audio rendering | fad | Positive number |
| Plugins, MIME types and language list | ph, fph, mh, fl | 32 hexadecimal characters each |
| Reported CPU concurrency and device memory | hc, fhc, fdm | Positive numbers |
| Time zone | ft | Named zone |
| Screen size | sw, sh | Positive numbers |

The SDK uses an offscreen drawing and synthetic audio processing. These measurements provide no evidence of screen or microphone recording. Display preferences, touch support, storage capabilities, browser properties and the notification permission field were populated as well. A populated boolean may be false. The SDK's browser private-browsing field `inc` was false throughout. Claude Incognito was visible in `u`.

## Reading the tables

Each tab has its own clock, in milliseconds. A phase begins when I start the action and ends at the next action or the observation cutoff. A blank image or SDK status means I saw no such request in that window. Image start times are relative to the start of the action. The initial unmeasured page loads are outside these windows.

Join the five images to their action windows by `phase`. Each `ui` matched the same account in both tabs. The account alias A in the table above, browser alias B1 and session alias S1 apply only to this test. The tab labels in the timing file are separate. The hit columns record literal searches, with 0 for no match. The HTTP referrer was origin-only. The SDK's separate `rf` field was absent.

In [fields.csv](fields.csv), 1 means the values matched and 0 means they varied. The last column compares only `active_incognito_reload` and `empty_incognito_same_url`. The 78 fields include routing, timing and constant values alongside the fingerprint signals. Counting them all as fingerprints would overstate the result.

## How to repeat

Use a dedicated test account. The third-party endpoint can receive real account and device data. The standard conversation stays in history. The service may retain Incognito conversations. Keep raw URLs and exports private.

1. In a new Claude Team tab, open Chrome's Network panel, preserve the log across navigation and leave normal delivery enabled. Start recording before reloading the standard composer. Inspect all requests to the Sift host, including images and scripts. Inspect initiators for requests to other hosts.
2. Send “For fictional Amberquill Observatory test 1, reply only with CopperOak73 spelled backwards. No tools.” Then use test 2 and MossReed65 in the same chat. Confirm the replies 37kaOreppoC and 56deeRssoM. Wait about 25 seconds from the second send, reload, check both replies and the generated title, then select New.
3. In a second tab start on New, turn on Incognito, observe the toggle separately, and reload while empty. Repeat with Lunarbrick Observatory and tokens TopazFin42 and IvyTree86. Confirm 24niFzapoT and 68eerTyvI. Reload about 25 seconds from the second send and check whether both turns remain visible. Exit Incognito.
4. Open the same Incognito URL observed on the active reload in the now-empty tab. Verify there are zero conversation turns. Compare decoded query values in memory against the active reload. In this run the empty control and active reload both used the bare flag. The earlier button-generated URL used an explicit true value. Exit the control.
5. Compare the image's `ui` against `usr.id` from Claude's own `/api/v2/rum`. See the [empty-page instructions](../../docs/verify-pixel.md) for checking identity and response details. Compare each known conversation ID and the organization ID against Sift traffic. Inspect the page URL, title, document referrer and HTTP Referer separately. Keep only equality results and field names.

## Scope and limitations

I observed Chrome network events in the two test tabs for about 99 and 112 seconds. The recorded windows had no reported event-buffer gaps. The first drafts included sequential keystrokes and the rest used text fill. All four responses were confirmed in the UI. The standard conversation ID matched its chat URL. The Incognito ID came from Claude performance reports for both turns. Some first-party reports could not be decoded. The Sift comparisons used the directly observed GET requests, which had no body.

I checked the request URLs, decoded query values and available ordinary headers for the two topics, four prompt markers, four reply markers, generated standard title, two chat UUIDs, workspace UUID, email patterns and chat paths. None matched. Every HTTP Referer was the Claude origin and the separate `rf` query field was absent. The Incognito title stayed generic. I did not inspect cookies or authorization headers, establish per-message UUIDs, rule out transformed content, or observe server-to-server traffic. No conclusion follows about retention, use after receipt, or other accounts, apps or builds.

The [Sift SDK](https://s-cdn.anthropic.com/js/s-122.js) matched all five script bodies. Decoded SHA-256 was `6c29720ae17cb55028e53b7e2805aed6f02d2d40e8e5735b9fcf307df7f98d9a`. Field meanings come from that version. See the [earlier endpoint attribution and network checks](../receipt/README.md). The CSVs are redacted observations. From the repository root, run `python3 -B checks/sift_multiturn.py` to cross-check the three tables and recalculate the counts from the equality flags. The check never regenerates the evidence. Only a fresh capture can independently verify the original values.
