# The third retry went somewhere else

[Story](../README.md) · [Failure ledger](../evidence/routing/fallback.csv) · [Repeat the test](reproduce.md)

## Ordinary use

After the matched runs, we opened four additional chats, a private and standard pair on each service. Each got the same synthetic text and one OK reply. These were fresh windows with no simulated failures. We counted 2,562 HTTP requests including 129 POSTs in the first 90 seconds of each tab. We saw no direct requests to Datadog or Intercom. We didn't open customer support. The only observed WebSocket host was `ws.chatgpt.com`.

| Plan and mode | HTTP requests | Monitoring records | Account + conversation | Also explicitly private |
|---|---:|---:|---:|---:|
| ChatGPT Business Temporary | 446 | 14 | 4 | 1 |
| ChatGPT Business standard | 523 | 11 | 2 | 0 |
| Claude Team Incognito | 737 | 153 | 13 | 7 |
| Claude Team standard | 856 | 163 | 14 | 0 |

No plaintext email pattern or synthetic prompt marker appeared in these 341 monitoring records. The email-bearing ChatGPT registration batches went to a different endpoint. Hosts include transition traffic. Monitoring counts start at 250 ms, excluding two unavailable early Claude bodies per tab. No capture truncation or selected monitoring parse errors were reported in these runs. [Hosts](../evidence/routing/destinations.csv) · [Monitoring](../evidence/routing/monitoring.csv)

We initially grouped the four `s-cdn.anthropic.com` requests under Anthropic. That concealed the Sift relationship. We had retained only counts, so we ran a [separate blocked test](sift.md).

## ChatGPT Business

One additional Temporary Chat produced 13 diagnostic events. All nine in the first two batches had `oai.skip_upstream=true`. The final batch carried four events for the same user and conversation.

| Event | Count | Skip upstream | Matched submitted message | Explicit Temporary flag |
|---|---:|---|---|---|
| ws stream summary | 2 | false | No | Absent |
| Turn exchange complete | 1 | false | Yes | True |
| Turn latency observation | 1 | true | No | Absent |

The completed turn recorded 7,136 ms from first input to Send, rounded. The browser posted the batch at 38.354 seconds after reload. The flag names and log path are visible in the [pinned client sources](../evidence/routing/routing-builds.csv). The URL's `ddforward` value specifies a relative `/api/v2/logs` path. It doesn't name an upstream host.

Chrome recorded 202 headers and an abort. The client cancels its response body on the success path. That is consistent with the observation. Events with both flag values traveled in the same request. A single status code cannot tell us which events were forwarded. The separate registration stream had six events with email, user ID and both chat identifiers. We did not observe an email in these diagnostic records. [Grouped flags](../evidence/routing/private-flags.csv)

### Did ChatGPT send the same fingerprints to a third party?

I couldn't confirm the same disclosure I saw with [Claude and Sift](claude-sift.md). In a separate ChatGPT Business test, I saw **four Cloudflare browser checks**. Each mode produced one when I reloaded the empty page and one when I reloaded after the reply. I saw none while typing or exchanging messages.

All four POSTs went to Cloudflare’s JavaScript Detections route on `chatgpt.com` and returned HTTP 200. **I couldn't read the bodies.** The same device ID appeared in ChatGPT’s own application and registration traffic across both modes. I couldn't establish whether Cloudflare received that ID, the Temporary Chat flag or specific browser fingerprints in those checks.

[Compare the two modes](../evidence/chatgpt-fingerprints/README.md) · [Action windows](../evidence/chatgpt-fingerprints/windows.csv) · [Destinations](../evidence/chatgpt-fingerprints/destinations.csv)

## Claude Team

In an additional ordinary Incognito run, 13 of 158 performance records contained the three matching IDs. Seven had an explicit Incognito flag. We exited at 69.948 seconds. An application request to `ConversationService/ReportViewing` included the conversation ID 107 ms later. The performance batch at 70.340 seconds didn't. We reloaded the blank composer at 93.600 seconds. Across the 104.379 seconds we saw no direct Datadog traffic. Exit timing tells us nothing about backend deletion.

### Two failures in one new Incognito chat

The browser's real user monitoring (RUM) library normally posted to `claude.ai/api/v2/rum`. We blocked direct Datadog destinations first, sent a synthetic message, saw OK and reloaded the same exchange for each trial. Only the monitoring responses were simulated. An early attempt using nonempty response bodies showed status codes without completed loads and no observed switch. The successful tests used completed empty responses.

* **Three 503s.** The original and first two retries targeted Claude. Retry three targeted the US5 Datadog browser intake with 41 decoded records identical to the first attempt. Two actions, `chat.conversation_open` and `chat.hub_stream_dial`, contained the account, organization and conversation. A separate 39-record batch followed 16 ms later with `app.rum_intake_fallback`, trigger `retries`, status 503.
* **One 403.** On a fresh reload, the next 39-record batch targeted Datadog 10.946 seconds after the first-party request began. Its fallback marker said `refused`, status 403.

Both 39-record batches included `chat.hub_stream_named_close` with `usr.id`, `usr.organization_id`, `context.conversation_uuid` and `context.is_incognito=true` on the same event. We compared all three IDs with the Incognito creation event. This is the critical distinction between the retried body and the next batch.

Of 119 decoded direct records, 116 matched account and organization, four also matched the conversation and two had all three plus the explicit flag. We found neither the synthetic marker nor a literal @ sign in those bodies. Two more blocked reload attempts had no readable body. All five showed `Network.loadingFailed` with reason `inspector` and no HTTP response from Datadog. An early reload exceeded the event buffer in the retry trial. Some interception handles expired during navigation. The original request, retries, direct failures and cause markers were captured. The refusal trial reported no truncation. These counts are observations, not an exhaustive inventory of background traffic.

### What the code says

In this build, a same-origin RUM resource timing entry can trigger refusal when the status is 401–499 excluding 408, 413 and 429. The URL must contain a Datadog request ID and must not end with the boot-crash suffix. The other branch checks both a retry count of at least three and a running counter of at least three counted retries with nonzero prior status. A counted retry with status zero resets that counter. Despite its name, `_dd.retry_after` here records the previous failure status. A trigger changes the route for 900,000 ms in this page when proxy routing is otherwise enabled.

We tested the 15-minute boundary offline using extracted expressions and a simulated clock. We did not measure 15 minutes of live traffic. [Source checks](../checks/README.md) · [Datadog's proxy documentation](https://docs.datadoghq.com/real_user_monitoring/guide/proxy-rum-data/)

These tests establish a route change and the fields on blocked attempts. They cannot establish normal server-side forwarding, which identifiers a proxy removes, the rate of failures, or Datadog receipt.
