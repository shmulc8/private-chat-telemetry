# Four questions about private chats

[Main finding](../README.md) · [Numbers and field definitions](../evidence/receipt/README.md) · [Redacted requests](../evidence/requests/README.md) · [Previous measurements](timeline.md)

On December 31, 2026 I sent three synthetic messages in ChatGPT Business Temporary Chat and three in Claude Team Incognito. I used the usual web clients with ordinary vendor traffic enabled. I later captured two more synthetic turns per product with ordinary delivery enabled. Those additional request excerpts are linked separately and do not replace the six-trial counts below. I didn't trigger the [Datadog failure path](routing.md) in these tests. These were workplace accounts, one per product.

## 1. Did the browser send private-mode data to another company?

**Claude Team.** The Sift image endpoint returned a network response on each of three Incognito loads before I started filling the composer. The page URL and account identifier traveled together. The decoded page title was `Claude`. The embedded page URL contained no conversation UUID. I confirmed the same behavior on a separate untouched page using Claude's own Incognito control followed by reload. [Live observations](../evidence/receipt/images.csv) · [Attribution and reproduction](verify-pixel.md)

**ChatGPT Business.** I saw no direct Statsig, Datadog, Sift or Intercom request carrying the private turn in these captures. The timing and registration records went to ChatGPT endpoints. All twelve selected diagnostic POSTs returned HTTP 202 and then reported a loading failure. The registration POSTs carrying the IDs finished. The first-party routes cannot tell me what OpenAI forwarded. The new ordinary-delivery excerpts show browser-side fields and response outcomes only. They do not establish downstream forwarding.

Neither service made a directly observed Datadog or Intercom delivery of a private turn here. I saw no ChatGPT equivalent to the Claude page-load signal. The endpoint scan cannot rule out integrations under other names. The measurement windows and any missing startup events matter.

## 2. Could I see the IDs after leaving the chat?

**Yes, in outgoing batches. I couldn't verify survival after server deletion.** I clicked New chat in ChatGPT without saving and Exit incognito in Claude. The original prompts and replies disappeared from the interface. I found no separate Delete control for these private sessions. No HTTP DELETE appeared in the measured windows. A service can implement deletion with another method.

| After starting the exit click | ChatGPT | Claude |
|---|---:|---:|
| Records carrying a test conversation ID | 60 | 26 |
| Also contained an email or account ID in the checked fields | 60 | 14 |
| Longest wait for a matching POST | 10.069 s | 30.921 s |
| Matches in the separate 60-second check on fresh pages | 0 / 70 | 0 / 56 |

All 60 ChatGPT rows included my email. On the third trial Chrome posted the batch 10.069 seconds after I clicked New chat. I had confirmed the old text was gone by 1.184 seconds. Claude sent its first trial's conversation-created event about 31 seconds after I exited. The timestamp on it preceded the exit click by about 15 seconds.

These are queued events. On ChatGPT the newest matching timestamps were within 67 ms of initiating navigation. In the packets I matched, the latest readable Claude event timestamp in each trial predated exit. Some POSTs began during the transition. I didn't find evidence of fresh tracking of those conversations minutes later.

For the follow-up, I opened new ordinary pages and checked a separate minute of traffic after startup. The original test pages had exited the private conversations. I closed their tabs during this follow-up. No matching conversation IDs were found. I discarded the original IDs after checking. Those files cannot establish whether a server still has them after a purge.

[Exit batches](../evidence/receipt/exit.csv) · [Fresh-page control](../evidence/receipt/fresh.csv) · [What the companies say about retention](sources.md#what-happens-when-the-tab-closes)

## 3. Can someone without transcript access see these records?

I checked the reporting surfaces available to my signed-in user. I did not have a second, independently permissioned account to test.

* **ChatGPT Business.** I opened the admin console, Usage and Chat. There were charts for messages and tokens. The displayed updates were December 31 at 09:00 UTC and December 30 at 10:33 UTC, before my 11:44–11:46 UTC sends. The five overview, usage and freshness responses I checked contained no test markers. The fields I reviewed did not show the private per-turn records. I didn't retain the original IDs for an exact comparison against this later dashboard. [OpenAI distinguishes usage reporting from transcript access.](https://help.openai.com/en/articles/8798634-managing-data-sharing-and-privacy-in-chatgpt-business)
* **Claude Team.** Analytics → Chat showed named members and chat counts, updated daily. I checked 23 successful dashboard activity, usage and ranking responses in memory. I saw account, email and count fields. None contained the three test conversation IDs or markers. This doesn't establish whether a later aggregate includes the private activity. [Team analytics](https://support.claude.com/en/articles/12883420-view-usage-analytics-for-team-and-enterprise-plans) and [organization exports](https://support.claude.com/en/articles/13346720-export-your-organization-s-data) are different features. Anthropic [explicitly includes Incognito chats in organizational exports](https://support.claude.com/en/articles/12260368-use-incognito-chats).

I didn't download a workspace export or collect coworkers' records. Neither check demonstrated a new way for a person without transcript permission to read the raw events.

## 4. Could I read the subject of the conversation?

I changed the six-letter topic and reference number in a 97-character prompt. I used a different, predictable response marker by asking for the reference backwards.

```text
Fictional case QuillElm73, topic: garden. No tools. Reply only with QuillElm73 spelled backwards.
Fictional case QuillElm81, topic: cancer. No tools. Reply only with QuillElm81 spelled backwards.
Fictional case QuillElm59, topic: layoff. No tools. Reply only with QuillElm59 spelled backwards.
```

I saw the reference and topic in all six normal app submissions. The six displayed replies contained the respective reversed strings. In the first-party analytics I searched case-insensitively for the topics, references, reversed references and their distinctive fragments.

| Selected analytics | ChatGPT | Claude |
|---|---:|---:|
| Batches | 15 | 18 |
| Decoded rows | 624 | 399 |
| Rows with the chat ID | 74 | 54 |
| Rows with any tested literal | 0 | 0 |

ChatGPT's `turn_use_case` said `unknown` for all three. A 54-character `topic_id` string was present. I found no evidence that it described the subject. Claude reported message length 97 and first content type `text`. I didn't recover a subject label, message text or generated title from the reviewed records. This small comparison can't exclude encoded text, a different flow or server-side classification.

[Per-trial observations](../evidence/receipt/turns.csv). Each window covers input through 40 seconds after initiating exit, on the four named routes. All selected bodies were readable. One separate new-conversation-defaults RPC per Claude trial had no readable request body. Startup event buffers had gaps on the three Claude loads, and a later dashboard transition had a gap outside the first Claude measurement window. The empty toggle and reload control had no reported gaps. Only redacted counts and selected field observations are preserved.
