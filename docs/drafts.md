# What happened when I never sent the draft?

[Story](../README.md) · [Browser actions](../evidence/interleaved/draft-windows.csv) · [Redacted event fields](../evidence/interleaved/draft-records.csv)

I entered the same 53 characters in ChatGPT Temporary Chat and Claude Incognito, selected all and pressed Backspace. I checked that both boxes were empty. I never sent the message.

Claude posted a `chat.composer_typing_latency` event **14.418 seconds after the clear command finished**. Its account and organization IDs were identical to those on the later Incognito reply timers. It counted 54 keydowns. The delay measures batching. I couldn't tell from that record when the draft disappeared or what it said.

I wanted to know if the counter tracked draft size. I opened four fresh Incognito tabs at the same time. In one I typed 17 characters, in another I typed 71. In a third I inserted the same 71 characters in one operation. I left the fourth idle. After the first reports arrived I pressed Backspace 17 times in each typed tab.

| Action | First keydown count | Second keydown count | Characters left |
|---|---:|---:|---:|
| Type 17, erase 17 | 17 | 17 | 0 |
| Type 71, erase 17 | 71 | 17 | 54 |
| Insert 71 at once | No report | No report | 71 |
| Leave idle | No report | No report | 0 |

**Typing 17 characters and erasing 17 characters produced the same count.** The counter alone was compatible with an empty box and with 54 characters left. I saw no characters or key names in the typing counters. Inserting text with a browser command is different from using a physical clipboard shortcut.

## Two reports, different fields

* In `claude.ai/api/v2/rum`, each of the five typing events had `usr.id`, `usr.organization_id`, `context.keydown_count` and `context.submit_observed_count=0`. Within each edited tab, both reports had the same `view.id`. The typing reports had no explicit Incognito flag or chat UUID. The browser received HTTP 202 and the requests finished.
* In `claude.ai/api/event_logging/v2/batch`, `claudeai.perf.interaction_histogram` carried `account_uuid`, `organization_uuid`, `incognito_mode=true`, total interactions and pointer interactions. The account and organization matched the typing events. HTTP 200. In the 71-character typing window the totals were 72 and 1. The insertion window had 1 and 1. In the select-all control, 57 minus 1 was 56 while the typing counter was 54. The two measures are not interchangeable.
* The [record table](../evidence/interleaved/draft-records.csv) aligns the two streams by tab and window order using the observer's log. This is a comparison, not proof of a unique cross-stream join. Multiple tabs shared an account and both edited tabs reported 17 interactions in their second window.
* I saw no selected turn event in any of the six controls. The ChatGPT control had no equivalent keydown report in the reviewed streams. The absence of the exact test markers in those streams doesn't establish what a different endpoint might send. The [earlier ChatGPT preparation request](measurements.md#why-the-longer-draft-test-mattered) is outside these streams.

## Repeat it

Use [the same isolation and measurement procedure](interleaved.md#capture-and-reproduction). Verify the private indicator, wait for page load and reset observation before input. Use no other typing in the test tabs. The two initial controls used the [BirchOrbit47 prompt](interleaved.md), sequential input with 44 ms requested delay, then select-all and Backspace near 9.3 seconds. Observe until 76 seconds. The ChatGPT diagnostic batch received 202 then failed to finish. The registration batch completed.

For the four extra Claude controls use the first 17 or 71 characters of `OrchidRiver` repeated seven times. Click the composer once in each non-idle tab. Use a requested 30 ms inter-key delay for typing and Chrome's `Input.insertText` for the single insertion. Verify the visible lengths. After the first reports, around 37.2 seconds, press Backspace 17 times in each typed tab. Verify lengths again. Observe to 66.6 seconds before clearing remaining synthetic text. Count a missing report as missing. Timing windows can change across runs.

This was exploratory, one tab per condition. The first draft pair started at 11:25:43.609 UTC and the four follow-ups at 11:26:40.073 UTC. Counters, page-view equality and timestamps are transcribed observations. The [earlier successful sends](measurements.md#why-the-longer-draft-test-mattered) sometimes also had a zero submission counter. Neither that counter nor the keydown count establishes that someone sent, erased or abandoned a message.
