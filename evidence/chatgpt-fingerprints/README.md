# Cloudflare browser checks in ChatGPT Business

[How this compares with Claude](../../docs/routing.md#did-chatgpt-send-the-same-fingerprints-to-a-third-party) · [Action windows](windows.csv) · [Destinations](destinations.csv)

*December 31, 2026 · Chrome on macOS · One Business workspace · One synthetic message per mode*

I saw **one Cloudflare JavaScript Detections (JSD) POST on each of four reloads**. All four went to a path under `chatgpt.com/cdn-cgi/challenge-platform/…/jsd/…`. Chrome reported a remote address, Cloudflare response headers, HTTP 200 and a completed transfer each time.

| What I did | Standard JSD POSTs | Temporary JSD POSTs |
|---|---:|---:|
| Reloaded the empty composer | 1 | 1 |
| Entered text, sent it and received a reply | 0 | 0 |
| Reloaded after the reply | 1 | 1 |

The standard conversation remained visible after the second reload. Temporary Chat reopened with a blank composer. I couldn't test a restored Temporary Chat the way I could [a restored Claude Incognito chat](../sift-multiturn/README.md).

## Which identifiers went where?

I compared values in memory across both tabs. The aliases below apply only to this run.

| Where I looked | Standard | Temporary |
|---|---|---|
| ChatGPT application request header `OAI-Device-Id` | Device A | Device A |
| ChatGPT registration field `DeviceId` | Device A | Device A |
| ChatGPT registration field `stableID` | Device A | Device A |
| JSD request header `OAI-Device-Id` | Absent | Absent |
| JSD request body | Opaque | Opaque |

The ChatGPT identifier could link the two sessions. Its presence alone doesn't tell me how it was generated. The four JSD requests had ordinary user-agent and platform headers and no query string. I couldn't determine whether their bodies contained that ID, an account ID, a chat ID, a Temporary Chat flag or canvas, audio or graphics fingerprints.

[OpenAI lists Cloudflare](https://openai.com/policies/sub-processor-list/) as a CDN and web hosting provider for ChatGPT Business. [Cloudflare describes JSD](https://developers.cloudflare.com/cloudflare-challenges/challenge-types/javascript-detections/) as a way to gather browser signals for bot detection. It [labels the source “JavaScript Fingerprinting”](https://developers.cloudflare.com/cloudflare-challenges/precursor/) when JSD contributes to a bot score. I couldn't see the scoring configuration for ChatGPT.

## Repeat the comparison

Use a dedicated test account. Normal delivery can send real identifiers. Standard chats remain in history. Keep raw captures private.

1. Open ChatGPT Business in Chrome. In DevTools, open Network and enable Preserve log. Start recording before you reload a blank composer. Keep normal cache and network settings.
2. Send “For fictional test CedarAtlas47, reply only with OK. No tools.” Confirm the reply. Reload about 36 seconds after sending. Record whether the conversation is still visible.
3. In a second tab, start recording before enabling Temporary Chat. Reload the empty composer. Repeat with PlumHarbor83 and reload about 32 seconds after sending. Check the mode and whether the exchange survived.
4. Filter for `/cdn-cgi/challenge-platform/` and distinguish script downloads from POSTs with `/jsd/` in the path. Check request headers, query strings, network status, remote address and completed transfers. Keep unreadable bodies marked unknown.
5. Separately compare the device header on ChatGPT requests with the two fields in decoded `/ces/v1/rgstr` events. Record equality only. Remove the filter to check the full destination list, including WebSockets.

## Reading the evidence

The CSVs are redacted transcriptions. Each tab has its own clock starting at the first measured action. Initial navigation before monitoring is excluded. Only the Temporary window includes a mode toggle. In each window, `request_and_socket_starts` counts HTTP request starts including redirects plus WebSocket creation events. The durations differ, so the totals don't measure the effect of switching modes.

The main capture included 736 standard and 764 Temporary HTTP starts, plus six WebSocket creation events per tab. All 71 POSTs targeted `chatgpt.com`. Of 58 requests Chrome flagged as having bodies, 54 parsed as JSON or newline-delimited JSON. The four opaque bodies went to the JSD route. The other HTTP host, `cdn.platform.openai.com`, served documents by GET without a query string or body.

I screened query keys, available ordinary headers, decoded JSON and parseable outgoing socket messages for common device and fingerprint field names. The main event stream reported no gaps. Separate child-frame and retrospective searches had incomplete coverage. The checks did not cover cookies, credentials, every encoded value or server-side forwarding.

Run `python3 -B verify.py` at the repository root to check the window totals against the destination table. The redacted data cannot independently verify the original identifier matches or reveal the opaque fields.
