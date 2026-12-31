# Evidence index

**Start with the [nine redacted requests](requests/README.md)** from the ordinary-delivery repeat. [JSON](requests/excerpts.json) · [Offline verification](../checks/requests.py) · [Capture procedure](../experiments/README.md)

Earlier studies include [six live image observations](receipt/README.md), [private turn timing](interleaved/prospective-monitoring.csv) and [batches after exit](receipt/exit.csv). The [blocked test](routing/sift.csv) is a different experiment.

[Main finding](../README.md) · [Four questions](../docs/four-tests.md) · [Original timing study](../docs/timeline.md)

The new JSON preserves machine-selected fields and labels. The older tables contain transcribed browser observations, equality checks and public-file manifests. Aliases are local to each study. For example, U2 in receipt/images.csv and U2 in interleaved/prospective-monitoring.csv refer to different services. They contain no authenticated traffic dumps. Counts from different experiments overlap in subject matter. Don't add them up as a population. Blank values mean unavailable or inapplicable. A recorded zero is an observation.

| Dates in 2026 | Data | Unit of observation |
|---|---|---|
| Dec 31 | [ChatGPT Business browser checks](chatgpt-fingerprints/README.md) | One synthetic message per mode. Four Cloudflare checks on reload. Both tabs used the same device ID in ChatGPT traffic. The check bodies were opaque. |
| Dec 31 | [Sift in both modes](sift-multiturn/README.md) · [78 keys](sift-multiturn/fields.csv) | Two synthetic turns per mode. Five image responses including an active and an empty Incognito page at the same URL. |
| Dec 31 | [Desktop cache counts](requests/desktop-counts.txt) | Separate read-only macOS check. Four matching login-page entries. [Method and limits](../docs/claude-sift.md#a-separate-check-on-my-mac). |
| Dec 31 | [Selected requests](requests/excerpts.json) | Two messages per service in one private chat each, plus ordinary and Incognito image controls. Two GETs and seven POSTs with selected fields and transport outcomes. |
| Dec 31 | [Interleaved conversations](interleaved/) · [field guide](../docs/interleaved.md) | Three exploratory and four prospective private turns per product. Separate clock origin for each phase. Monitoring and click files omit the opposite side of the comparison. The first grouping test used primary.csv. False in the monitoring finished column means Chrome reported a loading failure after HTTP 202. |
| Dec 31 | [Draft actions](interleaved/draft-windows.csv) · [draft fields](interleaved/draft-records.csv) | Two cleared private drafts plus four Claude Incognito controls. Begin, end, edit and POST times are relative to the measurement window in that tab. The single-insertion row has a product histogram and no typing report. The first two runs recorded the completion of the clear command only. |
| Dec 31 | [Actions](matched/actions.csv) and [events](matched/events.csv) | 15 windows. Join only on trial number. Clock origin is the start of each measured reload. `private` is 1 for a private send and 0 for a standard send. |
| Dec 31 | [ChatGPT](matched/chatgpt.csv) and [Claude](matched/claude.csv) | Four sends each. CID is conversation ID, MID is submitted message ID. The Claude `sent_has_cid` field refers to a particular message event. |
| Dec 31 | [Hosts](routing/destinations.csv) and [monitoring](routing/monitoring.csv) | Four more runs. Sum HTTP requests by host, monitoring events by batch group. A 202 and an abort can describe the same request. |
| Dec 31 | [Skip flags](routing/private-flags.csv) | One further Temporary Chat. Each row is a group. Sum the count column. Names are log labels, not evidence of location collection. |
| Dec 31 | [Fallback](routing/fallback.csv) | One further Claude Incognito chat, two local failure conditions. A row is a request. Same body group means identical decoded text. The 503 and 403 statuses were local. Two blocked reloads have no readable body. |
| Dec 31 | [Sift](routing/sift.csv) | Three tabs, two further synthetic chats and an empty control. Each row starts an action window. Image fields belong only to observed images. The `sdk_http` column describes the static script. |
| Dec 31 | [Builds](routing/routing-builds.csv) | Asset URLs and SHA-256 values for source checks, independent of browser counters. |
| Dec 28 | [Idle reloads](early/counts.csv), [content](early/content-batches.csv), [pointer actions](early/browser-input.csv) and [supplementary observations](early/notes.csv) | Earlier experiments. The file ID, message and email columns can overlap. Blank per-request email totals in the last two batches are intentional. |
| Dec 28 | [Ad configuration](ads/) | Signed-in and logged-out observations, script inventories and public digests. Numeric configuration keys are shared product settings. The account's segment value is omitted. |
| Dec 28 | [Device checks](devices/) | Public package comparisons and isolated browser observations. File size zero and an unavailable package member have different meanings. |

For the data collection boundaries and exact field paths see [measurements](../docs/measurements.md), [routing](../docs/routing.md), [Sift](../docs/sift.md) and [earlier tests](../docs/other-leads.md). The saved numbers won't independently prove a match, a server response or an absence. A new browser capture is needed for that. The synthetic fixtures under `experiments/` are examples only.
