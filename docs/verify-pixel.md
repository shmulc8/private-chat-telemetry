# Check the image request yourself

[Sift finding](claude-sift.md) · [Six live requests](../evidence/receipt/images.csv) · [Redacted request set](../evidence/requests/README.md) · [Earlier blocked controls](sift.md)

You don't need to send a message. I used Chrome with a signed-in Claude Team account. The following live check can send your real account ID, the page URL and other device or session data to Sift. Use a dedicated test account. If you want to prevent that, start with the [blocked procedure](reproduce.md#c-blocked-claude-experiments). A blocked request only shows what the client prepared.

For the [two-turn test in both modes](../evidence/sift-multiturn/README.md#how-to-repeat), I also compared the fingerprint fields on a live conversation and an empty page at the same URL. The steps below cover the empty-page control.

## In Chrome

1. Open a blank Claude chat. Open DevTools → Network, turn on **Preserve log**, then filter on `s-cdn.anthropic.com`. Keep normal cache behavior. Reload. Look for a GIF under `/images/`. The JavaScript download alone doesn't count.
2. With no text in the composer, select **Use incognito**. Verify the Incognito heading and note the URL. Watch the network for about 20 seconds. Then reload that same page and leave the box empty. My URL was `https://claude.ai/new?incognito=true`.
3. Compare the ordinary and Incognito image requests under **Payload → Query String Parameters**. Decode the embedded `u` field. Check the page URL, `ui` and `t`. I saw the same `ui` with both URLs. The flag was inside `u`, not a separate form field.
4. To check what `ui` identifies, find `claude.ai/api/v2/rum` in the same page load. Compare the full value with `usr.id` in a decoded report. A UUID-shaped string by itself is insufficient. The browser may show the batch as compressed bytes. Use the local parser below if the HAR preserves them.
5. Inspect status, MIME type, transferred bytes, remote address, cache status and whether loading finished. Look at the GIF in Preview. A cached response, a script download, an HTTP error and a fresh network GIF are different results. In the empty Incognito control the body started with GIF and the little-endian size fields at byte offsets 6 and 8 both read 1.

If the SDK or ordinary positive control is missing, the result is inconclusive. A button click without a subsequent reload is a negative control, not a complete Incognito-page test. Keep full URLs and HARs local. Even a sanitized HAR can contain account IDs in query strings.

The [new request capture](../evidence/requests/README.md) compares the image and a completed monitoring batch on the same Chrome document loader. The aggregate HAR checker can also match across tabs. For that reason, inspect the same page load directly.

## Offline comparison

With Python 3.10+ from the repository root, check the published rows or inspect a HAR from your own synthetic session.

```sh
python3 -B checks/receipt.py
python3 -B experiments/analyzer.py /private/path/to/test.har
```

The second command prints counts. Look for `sift_incognito_ui_matching_rum_usr_id_http_200_gif`. A positive value requires a matching first-party RUM user and a 200 GIF entry carrying the Incognito URL. It doesn't verify the image dimensions or TLS identity. Check those in the browser. The HAR could omit status, cache information or POST data. Use one isolated account per capture.

## Who serves the hostname?

I looked up the DNS alias and verified the HTTPS certificate for the **original** hostname. The browser reported the certificate name `b-0.hexagon-cdn.com`. My separate public TLS check found the same name, the organization Sift Science, Inc. and a subject alternative name covering `s-cdn.anthropic.com`. [Anthropic lists Sift](https://trust.anthropic.com/subprocessors) for fraud and abuse detection.

```sh
# Optional. Uses dig and a TLS handshake. No HTTP request or Claude login.
python3 -B checks/inspect_sift_tls.py
```

Compare with [the dated result](../evidence/receipt/tls.json). DNS entries and certificates can change. A hostname ending in anthropic.com alone would have missed this relationship. A certificate alone would not prove that my browser sent the request.
