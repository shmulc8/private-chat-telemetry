# From a send button to a private conversation

[Story](../README.md) · [Trial data](../evidence/matched/) · [Repeat the tests](reproduce.md)

The measurements below are for the original single-turn tests. See [the separate multi-turn experiment](interleaved.md) for the timing validation and the difference between turn and server message IDs.

## The two records

These paths refer to the original trials. The [new JSON](../evidence/requests/README.md) lets you compare a fresh pair of turns on each product. A dot in a field name can be literal, especially inside Datadog's `context`. Look at the deserialized object before assuming a nested path.

| Event | Identifying fields on that single event |
|---|---|
| ChatGPT `ChatgptTurnFinish` | `user.email`, `metadata.eventParams.userMessageMetadata.id`, `metadata.eventParams.userMessageMetadata.conversation.id`, `metadata.eventParams.userMessageMetadata.conversation.isTemporary` |
| Claude `chat.time_to_first_token` | `usr.id`, `usr.organization_id`, `context["chat.conversation_uuid"]`, `context["chat.is_incognito"]` |

Both records came from browser-generated diagnostics or product analytics. The account already had to authenticate to send the actual message. The additional copy in a different system is the data-minimization issue. Access to one such event can associate a particular private conversation with a user. Finding a name behind a numeric ID would also require a mapping. A monitoring system can legitimately use identifiers for troubleshooting. The measurements don't tell us whether permanent identifiers were necessary.

The two Temporary trials each had one such finish event with the flag true. The standard controls had false. We verified the ChatGPT conversation ID against the page URL and the message ID against the submission. For Claude, the Incognito page stayed on `/new`. We used the account, organization and conversation UUIDs on `chorus.conversation_created` with `incognito_mode=true` as the reference. The four Claude creation UUIDs were distinct. Both ordinary conversation UUIDs also matched the URLs.

The network recorder saw the normal application requests for validation. We excluded them when reconstructing the timelines. The controls and matching observations are separate from the data used for inference. The published tables omit original values and cannot be used to retrieve a conversation.

## How many records identified a turn?

The denominator matters. The 1,413 events with an email come from just the 1,425 registration records. The other diagnostic stream has its own denominator.

| ChatGPT registration records per run | Standard, typed or pasted | Temporary, typed or pasted |
|---|---:|---:|
| Email + conversation ID | 41 | 17 |
| Email + submitted message ID | 6 | 8 |
| Email + both | 4 | 6 |
| Email + at least one ID | 43 | 19 |

Each number repeated within the two runs for that mode. Adding the first two rows counts some events twice. For Temporary Chat the union is 17 + 8 − 6 = 19. Each event can be batched with many others. These counts measure records, not people, HTTP requests or unique disclosures. [ChatGPT counts](../evidence/matched/chatgpt.csv)

The completed exchange event `ChatgptConversationTurnTurnExchangeComplete` associated email, conversation ID, `turnId`, `serverMetadata.messageId` and `firstInputToSendMs`. Both message fields matched the submitted message in these single-turn tests. The duration agreed with `turn_analytics.first_input_to_send_ms` on a separate diagnostic event. We did the comparison locally. No server-side join was observed.

On Claude, `claudeai.message.sent` carried account, organization, message length and `is_incognito` in every run. Standard sends had the conversation UUID, private sends omitted it. Product batches returned HTTP 200. Every Incognito run also had 13 matching performance records in batches with HTTP 202, seven with explicit Incognito flags. In the standard runs there were 14 matching performance records, 11 sharing the interaction histogram's view ID. A view can include more than one action. [Claude counts](../evidence/matched/claude.csv)

## Reconstruct one exchange by hand

Use [events.csv](../evidence/matched/events.csv), trial 6, without looking at the action log. This was one ChatGPT Temporary Chat.

| Event or calculation | Time from reload |
|---|---:|
| Submitted lifecycle stage | 21,932 ms |
| Duration from first input to Send | 11,929.2 ms |
| Estimated start, 21,932 − 11,929.2 | 10,002.8 ms |
| Assistant response rendered | 42,784 ms |
| Turn finished | 42,810 ms |

Now open [actions.csv](../evidence/matched/actions.csv). Input automation began at 9,873 ms and the click at 21,811 ms. The differences were 129.8 and 121 ms. These include automation overhead. They aren't bounds on the accuracy of these fields in general.

For ChatGPT we paired submitted and completed stages of `CodexChatgptTurnLifecycleEvent` using the attempt ID. The latter contained the conversation ID. We used `ChatgptAssistantResponseRendered` and `ChatgptTurnFinish` as later milestones. For Claude we used the product timestamps for `claudeai.message.sent`, `claudeai.message.first_text` and `claudeai.message.perceived_ttlt`. We couldn't estimate when typing began on Claude. Rendering and first text have different meanings. This isn't a speed comparison.

Each measured window started at a reload. The eight submission trials covered 0.25–75 seconds, excluding a transition where some bodies were missing. The original submission capture reported no event-buffer truncation. Rules were chosen after looking at these fields. There was no blind holdout. The seven control windows were all standard mode. Only click and input starts had independent clock checks.

## Why the longer draft test mattered

On Claude we typed a 54-character draft and discarded it in the first 37.5-second window. We saw no typing report by cutoff. We tried again with a focus click and a longer pause. We cleared at 35.158 seconds. At 44.123 seconds a performance batch reported 54 keydowns, 55 total interactions and one pointer interaction. A subsequent window reported one keydown. Product analytics carried the two histograms at 61.570 seconds. The CSV describes the first histogram. The 8.965 seconds between clearing and the outgoing batch is a delivery interval. It doesn't show that clearing triggered a report.

For the two typed Claude sends, the differences between total interactions and pointer interactions were 54 − 2 and 55 − 3. For paste the differences were 3 − 3 and 2 − 2. The independent `chat.composer_typing_latency` counter reported 52 for typing and was absent for paste. Different keyboards, shortcuts, editing and other activity can change those values. The earlier [pointer test](../evidence/early/browser-input.csv) is a separate experiment.

ChatGPT's functional preparation route `/backend-api/f/conversation/prepare` reported `client_prepare_draft_length` 32–52 ms after input automation started across the four sends. The short unsent test reported length one 33 ms after input began. The two idle periods per service showed neither matching Claude typing reports nor ChatGPT draft preparation.
