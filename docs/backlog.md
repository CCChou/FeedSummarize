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

**Resolved.** The prompt lives in `domain/summarizer.py` as part of the
`Summarizer` domain service. It asks the LLM to select the top 5 most
newsworthy articles, summarize each in 2 sentences, and return title,
summary, url, and source as JSON. Prompt changes belong in domain, not in
the adapter.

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

## 5. Prompt ownership: domain vs adapter

**Decided.** This project is LLM-native — the variation to design for is
which LLM provider, not LLM vs. something else. Therefore:

- **`Summarizer`** is a domain service, not a port. It owns all
  summarisation business logic: prompt construction, selection rules,
  response parsing. It is not swappable via dependency injection.
- **`LLMClient`** is the port. It abstracts the actual API transport.
  Swapping providers (Groq → Anthropic → Ollama) means only adding a new
  file under `adapters/llm/` and updating `main.py`.
- `SummarizationInstruction` is not needed — the summarisation rules are
  business logic baked into `Summarizer`, just like any other domain rule.
