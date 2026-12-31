# What was already known

[New live measurements](four-tests.md) cover Sift responses, post-exit traffic, workspace reports and synthetic content markers. The [redacted request set](../evidence/requests/README.md) is an additional ordinary-delivery capture with values replaced by scoped aliases. [Inspect the independent DNS and TLS result](../evidence/receipt/tls.json).

[Story](../README.md) · [Method](reproduce.md) · December 31, 2026

**The existence of private-mode identifiers was already public.** Oliveira and colleagues' [Table 4](https://suarez-tangil.networks.imdea.org/papers/2027pets-leakylm.pdf#page=8) reports private-mode user and conversation IDs in web telemetry attributed to Datadog on both services, including an organization ID on Claude. The authors discuss account scope in [section 8.1](https://suarez-tangil.networks.imdea.org/papers/2027pets-leakylm.pdf#page=12). Their recipient attribution applies to their measurements. Our ordinary browser runs did not independently establish delivery to Datadog.

[Jazlan et al.](https://arxiv.org/pdf/2604.27438#page=4) describe ChatGPT's first-party event routes and private-mode experiments. [Bekos et al.](https://arxiv.org/abs/2610.37467) studied tracker activity across conversational platforms. [Symbolic Software's WhatsApp investigation](https://symbolic.software/blog/2026-12-30-whatsapp/) prompted us to ask what one observer could learn by joining separate reports. [Bellamy's Desktop cache](https://github.com/DavidBellamy/claude-sift-beacon-evidence) prompted our controlled Sift comparison.

Our test covers one ChatGPT Business workspace and one Claude Team workspace. Neither was an Enterprise plan. The contributions here are the [prospective timing and grouping test](interleaved.md), [Incognito editing controls](drafts.md), matched activity timelines, event-level field comparisons, locally triggered route changes with the destination blocked, and an empty-page control that distinguishes opening Incognito from sending a message. We make no first-discovery claim.

## What happens when the tab closes?

[OpenAI](https://help.openai.com/en/articles/8914046-temporary-chat-in-chatgpt) says unsaved Temporary Chats stay out of history and training and describes a possible safety copy for up to 30 days. See also [Business privacy commitments](https://openai.com/enterprise-privacy/) and [workspace access](https://help.openai.com/en/articles/8798634-managing-data-sharing-and-privacy-in-chatgpt-business). An Enterprise compliance feature does not establish Business administrator access.

[Anthropic](https://support.claude.com/en/articles/12260368-use-incognito-chats) says Incognito chats stay out of history and memory, are excluded from training, and can appear in organizational exports available to owners. It describes a default 30-day retention period. Anthropic also says time spent in Incognito can still count in a monthly recap when that feature is enabled. That policy statement is separate from the individual telemetry fields measured here. [Commercial retention terms](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data) discuss exceptions. [Export access](https://support.claude.com/en/articles/13346720-export-your-organization-s-data) is separate from access to raw monitoring data.

Neither guide gives a lifetime for the exact event fields in these tables. A missing sidebar entry is not evidence that an analytics row was deleted. A later finding of continued linkage would require a verified conversation purge and a subsequent matching record. We do not have those observations.

## Questions for the companies

* Why use an email address in a high-volume event stream when the same event already carries a user ID?
* Which operational questions require keeping the account, workplace, conversation and private-mode flag together? Could a short-lived identifier serve the same purpose?
* Does the direct Datadog path apply the same filtering as the normal proxy? Is the Incognito query flag necessary for Sift?
* Which roles can query these records, how long do the joins work, and what happens to them when the conversation expires?

These are open questions. The data do not establish a policy violation, unauthorized access, ad targeting or model training.
