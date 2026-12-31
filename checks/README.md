# Independent source checks

## Start with the redacted requests

Run `python3 -B checks/requests.py` from the repository root. It validates the [capture digest and field matches](../evidence/requests/README.md) using the selected JSON, including the differing message IDs on the follow-up. Repeat the live observation separately to verify the source.

## Optional macOS cache check

[Read the method and limitations](../docs/claude-sift.md#a-separate-check-on-my-mac) before running `python3 -B checks/desktop_beacons.py --local-mac` on your own machine. The default verifier never accesses browser caches.

## Earlier observation tables

Run `python3 -B checks/receipt.py` from the repository root for the offline checks. To compare current public DNS and TLS against the [dated observation](../evidence/receipt/tls.json), run `python3 -B checks/inspect_sift_tls.py`. The latter requires dig and network access. It performs no HTTP request.


The top-level verifier runs without browser access or downloads. These **optional** checks use public client assets. Scripts resolve paths relative to this checkout. Downloaded client code and the two release ZIPs are deliberately excluded from Git. An unavailable or changed build makes that check inconclusive.

## The proxy and fallback

From the repository root, use Python 3.10+, curl and Node 20 or later.

```sh
python3 -B checks/verify_routing.py --restore
node checks/verify_fallback.cjs
```

The first command downloads only missing entries in the [six-asset manifest](../evidence/routing/routing-builds.csv) over HTTPS to `raw/routing/`. Omit `--restore` for a local-only check. Each file must match SHA-256. The script checks ChatGPT event names, the ID exclusion rule, diagnostic path, response cancellation and Claude's user context, routing and scrubbing markers. Static strings cannot establish the effect of a server.

The Node test checks pinned digests, extracts three small expressions from the Claude bundle and runs them with synthetic input in a local VM. It uses stand-ins for imported aliases, a feature flag, the clock, observer and metrics sink. It checks response status boundaries, URL exclusions, retry sequences, resets and the timer. It sends no requests. Review the pinned code before executing. A VM context isn't a security sandbox. Never substitute an unreviewed file or edit the hashes to force a pass.

## Desktop comparison

Read the two distinct official URLs from [comparison.csv](../evidence/devices/comparison.csv). Save the universal ZIPs under `raw/desktop/` as `previous.zip` (20.3155.1) and `patched.zip` (20.3155.2). Allow about 812 MiB. These names are local labels. The script checks the ZIPs, ASAR headers and any bundled file without launching the app. It does not verify Apple code signing.

```sh
python3 -B checks/desktop.py > raw/desktop/rebuilt.csv
diff -u evidence/devices/comparison.csv raw/desktop/rebuilt.csv
```

The broader 17-build history and isolated browser tests are archived observations, outside this two-release checker.

## Ads segment

The historical public JavaScript inventories are [startup](../evidence/ads/startup.json) and [additional files](../evidence/ads/ad-related.json). If you have the matching archived bundles, place them by filename in `raw/ads/` and run `python3 -B checks/ads.py`. This checks their hashes and compares the locations of field references with the supplied configuration notes. This does not establish how a server assigned the segment.

## Sift

Run `python3 -B checks/sift_multiturn.py` to cross-check the [five live image observations](../evidence/sift-multiturn/README.md), timing windows and field comparisons.

Run `python3 -B checks/sift.py` to check the ledger timing, controls and redaction flags. See [the measurement](../docs/sift.md) for the historical Desktop comparison. Do not distribute personal Chromium cache entries.
