# How the analytics link private chats to an account

[Story](../README.md) · [Data](../evidence/interleaved/) · [Timing rule](../evidence/interleaved/timing-plan.md) · [Scorer](../experiments/score_timing.py) · [New redacted requests](../evidence/requests/README.md)

December 31, 2026. One ChatGPT Business workspace and one Claude Team workspace. The same signed-in user tested both rounds. These measurements are separate from the earlier [eight standard and private sends](measurements.md).

## First, change the conversation and keep the text

I opened two Temporary Chats and two Claude Incognito chats. Within each product I sent the same prompt in A, B and A again. I waited for the reply each time. Each reply was OK. I also entered the prompt in a third private tab per service, cleared it and waited over a minute without submitting it.

> For test BirchOrbit47 please reply only OK. No tools.

I wrote down [this test](../evidence/interleaved/plan.md) before opening the test pages. The grouping rule used the timestamp and conversation ID in one kind of record for each product. It had no access to the tab name, prompt, chat URL, conversation requests or click log. The operator knew the sequence. I checked the resulting labels against the source tabs. The [six selected records](../evidence/interleaved/primary.csv) gave A → B → A in both products, with a single account per product, all private flags true and six HTTP 202 responses. Neither unsent control produced the selected event.

On ChatGPT I used the registration event whose `metadata.eventParams["@type"]` ends in `.ChatgptTurnFinish`, with `time`, `user.email` and `metadata.eventParams.userMessageMetadata` (message `id`, `conversation.id` and `conversation.isTemporary`). The outer event name was `__protobuf_structured_event__`. Claude's event is the performance report below.

**Sorting by arrival would have got Claude wrong.** The first and third reports arrived together about 30 seconds into the test. The middle report arrived around 48 seconds in. Their embedded dates put the responses in the right order. [First-round click log](../evidence/interleaved/exploratory-clicks.csv)

## Could I throw out the product analytics too?

While looking at those six turns I noticed that both performance streams contained a date and a duration. I subtracted one from the other. The biggest difference from my automation log was 63.5 ms. That was an exploratory result. I fixed the rules and a 250 ms tolerance in the saved protocol before collecting the next set. This was a prospective check by the same operator. There was no independent preregistration or blind observer.

| Field | ChatGPT Business | Claude Team |
|---|---|---|
| POST to | `chatgpt.com/ces/v1/telemetry/intake` | `claude.ai/api/v2/rum` |
| Select | `turn_analytics.temporary_chat = true` | `action.target.name = chat.time_to_first_token` and `context["chat.is_incognito"] = true` |
| Account | `usr.user_id` | `usr.id` and `usr.organization_id` |
| Group by | `turn_analytics.conversation_id` | `context["chat.conversation_uuid"]` |
| Estimated send (ms) | `date - turn_analytics.time_since_prompt_sent_ms` | `date - context.duration_ms` |

ChatGPT explicitly reports the elapsed time since Send. Claude reports the wait for the first token. This is simple arithmetic. What makes it useful is that the same records say whose account, which conversation and which mode.

### Eight fresh private turns

I shuffled A, A, B, B separately per service. Both draws gave the same order, A → B → B → A. I used fresh tabs, filled the private composers with identical text and clicked Send in pairs. The two services share the same four click-start times at millisecond resolution. These are eight responses to four paired actions. Every reply was OK.

> For test LimeCove93, reply only OK. No tools.

The following times are milliseconds since a common start. Each prediction was made from one performance record. I sorted the predictions and assigned consecutive labels to new conversation IDs before comparing with the click log by rank. I fitted no offset. The letters here denote the same tab within one product only.

| Actual tab | Automation start | ChatGPT estimate | Difference | Claude estimate | Difference |
|---|---:|---:|---:|---:|---:|
| A | 4,874 | 4,927.6 | +53.6 | 4,950.0 | +76.0 |
| B | 27,271 | 27,316.3 | +45.3 | 27,335.4 | +64.4 |
| B | 46,855 | 46,913.1 | +58.1 | 46,902.1 | +47.1 |
| A | 66,538 | 66,576.0 | +38.0 | 66,587.7 | +49.7 |

For example, the first Claude report has date 7,495 and duration 2,545. Subtracting gives 4,950. The click call started at 4,874. Its 76 ms gap is the largest of the eight. Both products grouped all four turns correctly. All eight estimates came after the start of the corresponding click call. The difference includes automation and UI overhead. The browser and automation were on the same computer. This is not a clock accuracy guarantee or an estimate of when a remote server received a message.

[Eight monitoring records](../evidence/interleaved/prospective-monitoring.csv) · [Action log](../evidence/interleaved/prospective-clicks.csv) · [Six exploratory records](../evidence/interleaved/exploratory-monitoring.csv)

## What I checked after scoring

**Claude.** All four performance reports included the same account and organization IDs. The two first turns had `chat.message_index=0` and `chat.is_new_conversation=true`. Both follow-ups had index 1 and false. None was marked as a retry. The four corresponding `claudeai.message.sent` events omitted the conversation UUID. The creation events supplied the same two UUIDs as the performance reports. The performance fields alone were sufficient for the grouping. [Claude rows](../evidence/interleaved/prospective-claude.csv)

**ChatGPT.** The four timing records contained a user ID. I found no copy of my email in them. In the separate registration stream, each had exactly one corresponding `ChatgptConversationTurnTurnExchangeComplete` with my email. Conversation ID, server message ID, turn trace ID, request ID and first-input duration matched in all four cases. The registration batches completed with HTTP 202. [ChatGPT rows](../evidence/interleaved/prospective-chatgpt.csv)

There is an easy mistake here. Across the [three exploratory ChatGPT sends](../evidence/interleaved/exchange.csv) and four validation sends, ChatGPT's `turnId` matched `serverMetadata.messageId` on the first turn of all four chats. They differed on **all three follow-ups**. The field that matched the diagnostic `turn_analytics.server_ste_metadata.message_id` seven times was the registration exchange's `serverMetadata.messageId`. The older [single-turn examples](measurements.md) are accurate for those trials. The original HAR checker's stricter finish-event match can miss follow-ups.

I compared the values locally. I have no evidence of a server-side join or downstream delivery. The same workspace and user generated both sets. Aliases preserve equality within these experiments. A gap in alias numbering has no meaning.

## Capture and reproduction

1. Use dedicated test accounts and follow the [privacy precautions](reproduce.md#before-any-live-test). Start with the [saved protocol](../evidence/interleaved/timing-plan.md). Keep the raw traffic local. The automated browser used new tabs and scoped network observation. Direct known Datadog hosts and Sift image URLs were blocked in those timing tabs before visiting the private page. Ordinary first-party traffic was enabled. These blocks can change browser behavior. No proxy failures were simulated. The separate [redacted request set](../evidence/requests/README.md) used ordinary delivery and is not part of this blocked timing run.
2. Confirm private mode and an empty composer in each tab. The browser's rolling event buffer dropped events during startup. I reset the cursors after loading the pages, before input. None of the retained measurement windows reported truncation or a missing selected body. The results cover these windows only. The four selected routes were the two performance routes above and `chatgpt.com/ces/v1/rgstr` and `claude.ai/api/event_logging/v2/batch`. I decoded JSON, newline-delimited JSON and compressed bodies where applicable. No exact synthetic marker appeared in the selected decoded batches. I did not search every possible encoding or inspect backend storage.
3. Record a local reference time before input and the start of each automated click on the same clock. Record responses per request, including loading failures after HTTP headers. In both rounds every selected timing batch returned HTTP 202. Chrome subsequently reported a loading failure on each selected ChatGPT diagnostics POST. Claude's selected requests finished normally. The registration batches carrying the ChatGPT email completed with HTTP 202. See the [earlier cancellation check](routing.md). HTTP headers alone do not establish later processing.
4. Wait at least 60 seconds after the final response in the validation run. The first and second measurement windows began at 11:28:11.464 and 11:31:21.044 UTC respectively. The second stopped 61 seconds after confirming all replies. [Coverage](../evidence/interleaved/coverage.csv) counts the four routes, including unrelated startup events flushed during those windows. The data are manually transcribed projections of browser-side comparisons, not raw exports. The original clicks are recorded separately. The public files allow an arithmetic check. An independent verification of the traffic requires a repeat.
5. Run `python3 -B experiments/score_timing.py` for the published trials. For a fresh local capture use the [offline extractor](../experiments/README.md#reconstruct-a-private-timeline). It ignores app requests and product events. Browser exports sometimes drop binary bodies. A missing observation is inconclusive.

## Before I ever clicked Send

The [draft controls](drafts.md) answer a different question. An account-linked keyboard counter can appear without any conversation being created. It is a poor way to count sent messages.
