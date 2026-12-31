# How ChatGPT and Claude analytics link private chats to accounts

[Main finding](../README.md) · [New live tests](four-tests.md) · [Redacted requests](../evidence/requests/README.md)

*Shmulik Cohen · December 31, 2026 · ChatGPT Business and Claude Team in Chrome*

This is the technical walkthrough behind the main finding. The reports measuring how long ChatGPT and Claude took to answer me also showed which messages belonged to the same private chat and when I returned to it.

I opened two Temporary Chats in ChatGPT and two Incognito chats in Claude. I sent the same message four times on each service. Once in A, twice in B, then back to A. Every answer was “OK.”

Then I set aside the conversation requests, the page URLs and even the analytics events that say “message sent.” I kept one kind of performance report from each service.

![Timing reports put the first and last messages in chat A and the two middle messages in chat B on both services.](../timeline/private-turns.svg)

**I got the order right on both services. The largest gap between my estimate and the start of an automated Send click was 76 milliseconds.** That's across eight messages sent in four pairs on one computer.

The same reports carried my account ID, the conversation ID and a flag saying the chat was private. Claude included my organization ID and the position of the message in the conversation. On ChatGPT I could match every turn to my email in a separate analytics stream.

I was signed in. Of course the chat service knew who I was. What I hadn't expected was how much of that activity I could follow just by looking at the data used to troubleshoot a slow reply.

[Check the eight records](../evidence/interleaved/prospective-monitoring.csv) · [Compare the click log](../evidence/interleaved/prospective-clicks.csv) · [Reproduce the calculation](interleaved.md)

## Take one slow reply

The last ChatGPT timing event was stamped 82.604 seconds into the test. A field called `time_since_prompt_sent_ms` said the prompt had gone out 16.028 seconds earlier.

82.604 − 16.028 = **66.576 seconds**. My automation started clicking Send at 66.538.

Claude's report measured time to first token. Subtracting that duration from the event timestamp gave me the same kind of estimate. Sorting by when the reports arrived would have led me astray. In an earlier run, Claude batched the first and third replies together. The second turned up 18 seconds later.

I noticed this calculation while looking at six earlier sends. Before trying it on the eight fresh ones above, I [wrote down the rule](../evidence/interleaved/timing-plan.md) and set the cutoff at 250 milliseconds. I used the same computer and one account per product, clicking in pairs. I shuffled the order for each service and happened to get the same sequence twice. I knew the order while running the test. The scorer groups the events before it reads the click log.

I don't know who can query these records or how long the link lasts. I didn't recover any chat text. The browser sent the timing batches to each company's own domain. Both endpoints returned HTTP 202. Chrome then reported a loading failure on the ChatGPT diagnostics requests. The [separate batches with my email](../evidence/interleaved/prospective-chatgpt.csv) finished normally.

## Where the email came from

The timing reports didn't contain my email. I found it in `ChatgptConversationTurnTurnExchangeComplete`, in a different stream. For each of the four turns, the two reports agreed on the conversation, server message, request and trace IDs. Even the time between my first input and Send matched.

There's a trap if you try this yourself. On the first message in a chat, `turnId` and `serverMetadata.messageId` were identical. On every follow-up I checked they differed. Matching the server message ID worked on all seven ChatGPT turns across the two rounds. [Exact fields and the mismatches](interleaved.md#what-i-checked-after-scoring)

[Oliveira and colleagues](sources.md) had already found account and conversation IDs in private-mode telemetry on both services. I wanted to see what someone could reconstruct from those records on paid workplace plans. That's how I ended up following a field that seemed to disappear in Incognito.

## The ID that disappeared

In my original single-message tests, I compared the event Claude sent when I clicked Send in each mode.

In a standard chat, the event called `claudeai.message.sent` included the conversation ID. In Incognito, the field was gone. I repeated the experiment, pasting the text this time. Same result.

So I looked for the event that created the conversation.

| In each of the two Incognito runs | Account and organization | Conversation ID | Explicit Incognito flag |
|---|---|---|---|
| Message sent | Yes | Absent | Yes |
| Conversation created | Yes | Yes | Yes |
| Performance reports with all three IDs | 13 of 13 | 13 of 13 | 7 of 13 |

The creation event gave me the ID to search for. Thirteen performance records came back in each run. One measured the wait for the first token. They all shared a page-view ID with a report counting my interactions. In the typed run, that view ID also led to a count of 52 keydowns.

My prompt was 52 characters long.

## What if I never clicked Send?

I typed 17 characters into an empty Claude Incognito chat. I waited for the first performance report, then hit Backspace 17 times. I never sent the message.

The first report counted 17 keydowns. The next one also counted 17. Both carried my account and organization IDs. By the time the second report went out, the box was empty.

In a second tab I ran the same test in parallel, starting with 71 characters. This time I had 54 characters left. The second report still said 17.

| What I did in Incognito | First keydown count | Second keydown count | Characters left |
|---|---:|---:|---:|
| Typed 17, erased 17 | 17 | 17 | 0 |
| Typed 71, erased 17 | 71 | 17 | 54 |
| Inserted the same 71 characters in one operation | No report | No report | 71 |
| Left the tab idle | No report | No report | 0 |

In a separate run I cleared the whole draft before the first report went out. Claude sent the counter about 14 seconds later. I saw no individual keys or draft text in the report. The typing event had no chat ID or Incognito flag. A separate interaction report carried the same account and organization IDs and explicitly said Incognito. [Draft records and controls](drafts.md)

In the earlier standard-mode draft test, the typing report also said `submit_observed_count=0`. I thought that might tell me when someone abandoned a draft. Then I checked two typed messages Claude had answered. Both said zero too.

On ChatGPT, the first request preparing a draft reported a length of one when I typed, and 52 when I pasted. That was a separate application request. I couldn't reliably tell a paste from typing using ChatGPT analytics alone.

## How the original test worked

Before the two-chat experiment, I used the same prompt in standard and private mode on both services, once typed and once pasted.

> For test CedarTrail72Q reply with only OK. No tools.

Using just the analytics, I could place **all eight sends**, tell which four were private and follow the response milestones. The event timestamps landed 41 to 136 milliseconds after the automated clicks began. None of the seven idle or discarded-draft windows produced a send.

For example, [trial 6](measurements.md#reconstruct-one-exchange-by-hand) put my first input about 10 seconds after reload, Send at 21.932 seconds and the end of the turn at 42.810 seconds. The timeline had my email address on it.

In this first experiment I used the explicit send events. The interesting part was everything I could attach to them. This was a retrospective check on one workspace per product. [Explore the eight timelines locally](../timeline/README.md) · [See the underlying rows](../evidence/matched/)

### How often was my email there?

Of 1,425 events in ChatGPT's registration stream across the four runs, 1,413 carried my email. That includes a lot of startup and experiment traffic. I wanted to know how many referred to the message I'd just sent.

In each Temporary Chat, 19 events had my email and either the message ID or the conversation ID. Six had all three.

A second stream contained a diagnostic record with the two IDs and the time from my first input to Send. No email. I searched the first stream for those IDs and got my email back. In one Temporary Chat the interval was 11.929 seconds. The same duration was in both streams.

That left a question I couldn’t answer by matching IDs. Did any of these reports go directly to another company?

## On the third retry, the destination changed

In a separate destination test I ran four chats and counted 2,562 HTTP requests. I saw no browser request directly to Datadog or Intercom. Both chat clients sent monitoring data in Datadog formats to their own domains.

Then I found a second destination in [Claude's JavaScript](https://assets-proxy.anthropic.com/claude-ai/v2/assets/v1/shared-l-p-m-w-14-BmVUI1p1.js).

I blocked direct Datadog traffic in the test tab first. I opened a fresh Incognito chat, got my answer, then made only the monitoring endpoint appear unavailable locally. I reloaded the same chat for each test.

| Attempt with the same 41 records | Address the browser chose | Result |
|---|---|---|
| Original | `claude.ai` | Simulated 503 |
| Retry 1 | `claude.ai` | Simulated 503 |
| Retry 2 | `claude.ai` | Simulated 503 |
| **Retry 3** | **`browser-intake-us5-datadoghq.com`** | **Blocked in Chrome** |

The decoded body was identical. Two events still carried my account, organization and conversation IDs. Sixteen milliseconds later another batch headed for Datadog. This time a single event had all three IDs **and** `is_incognito=true`.

One completed 403 on a fresh reload was enough to trigger the second route too. Claude even logged why it switched, in an event called `app.rum_intake_fallback`.

**I stopped those requests before delivery.** This shows what the client attempted under simulated failures. It says nothing about how often the failures happen in production or what Datadog received. [Request-by-request evidence](../evidence/routing/fallback.csv) · [Both triggers and the 15-minute timer](routing.md)

On ChatGPT, I found `temporary_chat=true` and `oai.skip_upstream=false` in one completed-turn record. Other events in the very same request had the skip flag set to true. The browser showed me the instruction. Only the server could tell me what it did with it. I found no evidence that Datadog received my email.

## The chat I never started

**Update.** I subsequently repeated this with ordinary delivery enabled. [The Sift endpoint returned a one-pixel GIF](claude-sift.md) on an empty Incognito reload. I then [reloaded an active Incognito conversation](../evidence/sift-multiturn/README.md). The image carried the same account ID and fingerprints as the standard composer in that test. The blocked experiment below came first.

I had also overlooked a hostname in those 2,562 requests. It ended in `anthropic.com`, so I'd counted it under Anthropic. [David Bellamy's Claude Desktop cache files](https://github.com/DavidBellamy/claude-sift-beacon-evidence) gave me a reason to look again. The hostname belonged to an integration with Sift, a fraud detection provider. His September sample contained a readable conversation title.

I tested the web client with two new synthetic chats. I let the Sift library load and blocked its tracking images. I couldn't reproduce the title finding. All eight images I observed had the same title, `Claude`.

The next field was more interesting.

| Selected field in the blocked image URL | Empty standard page | Empty Incognito page |
|---|---|---|
| `t` | Claude | Claude |
| `u` | `https://claude.ai/new` | **`https://claude.ai/new?incognito`** |
| `ui` | My Claude account ID | The same account ID |

The earlier blocked run recorded the shorter `?incognito` form. The later ordinary-delivery reloads recorded `?incognito=true`. Both forms appeared in separate runs. In the empty control I opened a fresh Incognito page and typed nothing. The browser sent the mode-bearing URL after reload. Clicking the mode button alone produced no image during the measured control window.

The live image identified the account loading the empty page. I never sent a message in that control. [Sift experiment and controls](sift.md)

## What private means here

[OpenAI](https://help.openai.com/en/articles/8914046-temporary-chat-in-chatgpt) and [Anthropic](https://support.claude.com/en/articles/12260368-use-incognito-chats) describe what happens to history, memory, training and retention. Neither promises anonymous analytics. I found no prompt text in the decoded analytics I tested. Knowing a chat ID gave me no demonstrated access to a transcript.

The question I'd ask both companies is simple. When the conversation goes away, what happens to the records that still say who had it?

## Check my work

* **Start offline** with `python3 -B verify.py` from the repository root. Python 3.10+ is enough. The command scores the new timing test, checks the redacted tables, rebuilds the original timelines and tests the parsers on synthetic data. It makes no requests.
* **Repeat the tests** using the [experiment protocol](reproduce.md), [local HAR analyzer](../experiments/README.md) and [client code checks](../checks/README.md). Use a dedicated test account. Keep browser captures private.
* **Follow the other leads** through the [file upload, ads segment, Gemini comparison and Claude Desktop investigation](other-leads.md).
* **Compare earlier work** in [sources, scope and open questions](sources.md). Earlier researchers already reported private-mode identifiers. The evidence here is for the specific workplace plans, builds and conditions tested.

I used Codex to automate the browser experiments, compare identifiers in memory and prepare these materials. The [evidence](../evidence/README.md) consists of redacted observations, including a new allowlisted request excerpt set. I didn't retain raw authenticated traces. You can check the arithmetic here. To verify the original field matches independently, you'll need a fresh capture.
