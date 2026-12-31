# The other leads

[Story](../README.md) · [Evidence index](../evidence/README.md)

## The file had a number too

In an earlier ChatGPT Business Temporary Chat on December 28 we cleared a synthetic draft, uploaded a [90-byte synthetic file](../evidence/early/JuniperLedger57VQ.txt) and sent a 114-character prompt asking for OK. The user message and file registration contained the expected test values. Chrome reported a 201 for storage but did not expose the upload body. Across nine registration requests, seven diagnostic requests and seven metric flushes we looked for separate markers for the draft, prompt, file name and contents. We also checked two existing titles. No literal matches appeared in the inspected analytics.

Ten registration events associated the email with the exact file ID, nine with its size and eight with the MIME type. We couldn't link that file ID to one particular message using the retained counts alone. Of 768 registration events, 763 had the email. In the last two requests only a combined email tally survived. The 49-event batch with both Temporary IDs surfaced on reload and its HTTP outcome was missing. The December 31 tests separately observed successful responses. [Earlier batches](../evidence/early/content-batches.csv) · [Additional checks](../evidence/early/notes.csv)

## Three idle browsers

We reloaded each signed-in service twice. [Idle counts](../evidence/early/counts.csv) show the email in 400 of 402 ChatGPT Business registration events, zero of 18 diagnostic records, zero of 36 counter or histogram records, zero of 261 Claude records across three streams, and zero of 177 Gemini log rows. The products use different streams and sampling. No address match doesn't mean no stable identifier.

In another idle check, a single registration POST had 131 of 132 events with the address. Chrome saw a 202 from chatgpt.com with Cloudflare edge headers. There was no direct browser evidence of delivery to a commercial Statsig endpoint, Amplitude or advertisers. A library name in a bundle doesn't identify the operator of a server.

The [pointer experiment](../evidence/early/browser-input.csv) began with 60 pointer moves, then typing, then five clicks. Claude recorded five pointer interactions for those clicks. The typing windows showed 54 and 17 keydowns. On Gemini we saw five events around the clicks, then three events within 43–58 ms of three spaced clicks. We didn't establish an equivalent typing counter on Gemini. We found neither individual key values nor mouse paths in the reports we decoded. Some binary traffic remained unreadable.

## The ads field on a paid account

A blank ChatGPT Business page sent 130 of 131 registration events with a populated email and both representations of `ads_segment_id`. The browser already had the segment in its initial document. The same number later appeared on the signed-in user response. A logged-out page had no segment but the same four configuration keys keyed by this ID type.

Of 256 application scripts searched on a separate load, three accounted for all eleven literal hits. The code used the number as a Statsig grouping input. We saw a default configuration read concerning image generation while streaming. The separate signed-in ads gate was false. We couldn't determine how OpenAI assigns the number, whether it is random or what other systems use it. There is no evidence here of ad delivery, interest profiling, sale of data or advertising based on prompts. [Redacted observations](../evidence/ads/) · [Source checks](../checks/README.md)

## How the investigation started

The [original Hacker News thread](https://news.ycombinator.com/item?id=51080837) and [LiteLoaderCC report](https://github.com/LiteLoaderCC/claude-risk-control-report/blob/main/README.en.md) concerned Claude Desktop. We compared 17 macOS packages. A web reporting caller was present in the December 8 sample. The first sampled desktop file appeared on December 15. The 255,597-byte `umber-finch.bin` in 20.3155.1 was absent in 20.3155.2. The two signed packages still contained the web endpoint string. Package dates bound these observations, not website deployments. [History](../evidence/devices/release-history.csv) · [Two-build comparison](../evidence/devices/comparison.csv)

The browser client contained code for a report to `device_check_token`. We didn't see a POST there on two signed-in reloads. An early buffer dropped some events in the first run. We also checked Resource Timing. A separate browser test of performance events found the interaction counts described above. They came from the normal monitoring streams.

The [22 dynamic assets](../evidence/devices/browser-assets.csv) included 20 with empty counterparts in both desktop builds. Among the 20 were six direct WebAssembly wrappers, 13 encrypted wrappers and one cryptographic helper. In two isolated starts with empty configuration, each of the six triggered reads of user agent and prerendering state. A separate local helper test returned 23 browser properties, 42,240 bytes from a canvas drawn by the helper, and two WebGL strings. These observations establish local capabilities only. We did not recover the contents of the 13 protected modules or observe a production challenge payload. [Helper counts](../evidence/devices/privacy-check.json) · [Isolated browser observations](../evidence/devices/six-module-observations.json)
