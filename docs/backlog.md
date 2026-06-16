# Backlog

Tracked design decisions, open questions, and improvements. Not a strict
priority order — re-evaluate before picking up any item.

---

## 1. Miniflux filtering mechanism

**Problem:** Currently we fetch the most recent N unread articles with no
further filtering. In practice, some feeds may be noisy, some articles
duplicated, or the user may want to filter by feed category or recency.

**Open question — which layer?**
- Filtering by Miniflux category/feed ID belongs in the **adapter**:
  the Miniflux API supports query params (`category_id`, `feed_id`) and
  this is source-specific knowledge.
- Filtering by domain rules (e.g. "only articles from the last 24 hours",
  "skip articles shorter than N words") belongs in the **domain service**
  (`SummarizationService.filter_summarizable()`), as it is provider-agnostic
  business logic.
- Decide before implementing: does the rule exist regardless of the source,
  or is it only meaningful for Miniflux?

---

## 2. Article limit in `is_summarizable` / domain service

**Problem:** The article cap (`MINIFLUX_MAX_ARTICLES`) is currently enforced
at the adapter level as a Miniflux API query param. This means the domain
has no knowledge of or control over how many articles enter the pipeline.

**Options:**
- Add a `max_articles` guard to `SummarizationService.filter_summarizable()`
  so the domain can enforce it independently of the source.
- Keep the cap at the adapter and treat it as a fetch concern, not a domain
  concern.

**Consideration:** if we add a second source (e.g. Facebook), each adapter
would need its own cap. A domain-level guard would be a single place to
enforce the limit regardless of source.

---

## 3. Prompt engineering

**Problem:** The current batch prompt is minimal and produces inconsistent
results. Improvements to consider:
- Add a system prompt / persona ("You are a concise news summariser…")
- Specify language / tone (neutral, bullet points vs. prose)
- Handle articles in languages other than English
- Experiment with asking for a one-sentence vs. two-sentence summary per
  article

**Note:** see item 5 below before deciding where the refined prompt lives.

---

## 4. Test brittleness for `Summary` content

**Problem:** Tests that assert on the exact text of an LLM-generated summary
will be fragile — the output varies between runs and model versions.

**Current state:** `LLMSummarizer` tests mock `LLMClient.complete()` and
assert on the mock's return value, so they are stable. The risk is in any
future test that calls the real LLM or asserts on specific summary text.

**Guideline to capture:** tests for `LLMSummarizer` should only assert on
structure (count, field presence, URL/title preservation) — never on the
exact summary string. Any test that needs to check summary content should
use a `FakeSummarizer` that returns deterministic output.

---

## 5. Open design question: does the LLM prompt belong in the domain?

**Context:** `LLMSummarizer` (adapter) currently owns prompt construction.
The `Summarizer` port (domain) only defines the `summarize()` contract.

**Argument for moving the prompt to domain:**
- The prompt encodes domain knowledge: what "a good summary" means, how
  many sentences, what to focus on. This is business logic, not
  infrastructure.
- If the prompt lives in the adapter, swapping the LLM provider risks
  accidentally changing summarisation behaviour (different prompt per
  adapter).

**Argument for keeping the prompt in the adapter:**
- Prompts are tightly coupled to LLM-specific constraints (token limits,
  JSON output format, model quirks). A non-LLM `Summarizer` (e.g.
  extractive summarisation) would have no use for a prompt at all.
- Leaking LLM concepts into the domain breaks the rule that domain must
  not know about third-party technology.

**Possible middle ground:**
- Define a `SummarizationInstruction` value object in domain (what to
  summarise, in what style) and let the adapter translate it into a
  provider-specific prompt. The domain owns the intent; the adapter owns
  the encoding.

**Decision:** deferred. Revisit when a second `Summarizer` implementation
is added or when prompt logic grows complex enough to warrant it.
