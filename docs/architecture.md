# Architecture

This document defines component design, data flow, domain model, and port
contracts. See `docs/project-layout.md` for folder structure and
`CLAUDE.md` for the rules that must be followed on every task.

## Dependency Direction

```
main.py ──► use_cases ──► domain
   │                        ▲
   └──────► adapters ───────┘
```

- `domain` depends on nothing — it is the most stable layer.
- `use_cases` depends only on `domain` (entities, value objects, ports).
- `adapters` depend only on `domain` — they implement domain ports and use
  domain entities. They do not import `use_cases`.
- `main.py` is the composition root. It is the only place that knows about
  all layers and wires them together.

The current adapters (`MinifluxArticleSource`, `LLMSummarizer`, `SlackPublisher`)
are all *driven* adapters — they are called by the application, not the other
way around. If a *driving* adapter is added in the future (e.g. a CLI command
or HTTP endpoint that triggers a run), that adapter would depend on `use_cases`.

## Data Flow

```
┌────────────────┐    ┌────────────┐    ┌─────────────┐
│  ArticleSource │ -> │ Summarizer │ -> │  Publisher  │
└────────────────┘    └────────────┘    └─────────────┘
    (adapter)            (adapter)         (adapter)
         \                   |                  /
          \                  |                 /
           \           SummarizeUseCase       /
            \________________|_______________/
```

| Concept | Layer | Notes |
|---|---|---|
| Article fetching | `domain` + `adapters/article_source` | Article entity and the adapter that fetches from Miniflux |
| Summarization | `use_cases` + `domain` + `adapters/summarizer` | Use case orchestrates; domain holds business rules |
| Publishing | `domain` + `adapters/publisher` | Mail / Slack / Line push channels |

## Domain Model

The domain follows DDD principles within a clean architecture. Entities carry
behavior that enforces domain rules. Value objects are immutable data with no
identity. Neither may import any third-party package.

### `Article` — Entity (`domain/article.py`)

`Article` represents a piece of content fetched from a feed. As a domain
entity it should carry behavior — methods that enforce domain rules about
what makes a valid or relevant article. Simple field validation and domain
predicates (e.g. checking recency or whether content is present) belong here,
not in the use case or adapter.

`source` identifies where the article came from (e.g. a feed name). It is a
domain concept, not a technical term tied to Miniflux or RSS — this keeps
`Article` stable if the content source changes (e.g. Facebook groups later).

### `Summary` — Value Object (`domain/summary.py`)

`Summary` is the immutable output of the summarization step. It has no
behavior and no identity — two summaries with the same fields are equal.
It lives in `domain/` because the `Publisher` port contract depends on its
shape; moving it outside domain would break the dependency direction.

### Domain Service

When real business rules about the summarization process emerge — such as
filtering which articles qualify, or grouping articles by source before
summarizing — they belong in a domain service in `domain/`, not in the use
case. Do not add a domain service speculatively; add it when a concrete rule
has no better home.

## Ports (`domain/interfaces.py`)

The three port interfaces define the contracts that adapters must satisfy.
All three live in a single `interfaces.py` file. Split into separate files
only if an individual interface grows beyond one method and the file becomes
hard to scan.

- `ArticleSource` — fetches unread articles from an external feed source
- `Summarizer` — takes a list of articles and returns a list of summaries
- `Publisher` — receives summaries and pushes them to a notification channel

## Use Case (`use_cases/summarize.py`)

`SummarizeUseCase` is a pure orchestrator. It sequences calls to the three
ports and nothing else. Domain logic must not accumulate here — if logic
belongs to an entity, value object, or domain service, it goes there instead.

The concrete adapter implementations are chosen at composition time in
`main.py` and injected into the use case. The use case has no knowledge of
which implementations are wired in.

## Naming Reference

| Concept | Interface | Example implementation(s) |
|---|---|---|
| Article fetching | `ArticleSource` | `MinifluxArticleSource` |
| Summarization | `Summarizer` | `LLMSummarizer` |
| Publishing | `Publisher` | `SlackPublisher`, `MailPublisher`, `LinePublisher` |

Naming rationale:
- `ArticleSource` over `ArticleRepository`: read-only access to external
  data, not a persisted aggregate — "Source" fits `fetch_unread()` better
  than Repository-style semantics.
- No `Port` suffix on interfaces: the `ABC` base class signals "interface";
  concrete implementations are distinguished by a technology prefix.
- `Publisher` not `SummaryPublisher`: multiple *channels* are expected
  (Mail/Slack/Line), not multiple *purposes* of publishing.

## Boundary Checklist

Before adding or changing code, ask:

1. If a dependency needs to be swapped (e.g. LLM provider), how many files
   change? Expected: only a new/changed file under `adapters/summarizer/`
   plus wiring in `main.py`.
2. Does `domain/` or `use_cases/` contain `import openai`, `import httpx`,
   or similar? If yes, the boundary is broken.
3. Does the new adapter correspond to an explicit port in `interfaces.py`?
   If not, define the port first.
4. Is new logic going into the use case? Ask whether it is domain logic
   (entity behavior, value object invariant, or domain service rule) instead.

## Why This Architecture

This is a personal learning project. The boundary is kept deliberately because:
- Facebook as a source, different LLM providers, and new notification
  channels are all expected — clear boundaries keep the cost of change low.
- `use_cases` and `domain` may be reused when extending toward an AI agent.
- Clean architecture and DDD are explicit learning goals.

Avoid over-engineering: no DI framework, no speculative ports, no
`import-linter` enforcement at this stage.

## Open Design Questions

- LLM provider choice (OpenAI-compatible API vs. local via Ollama)
- Scheduling mechanism (cron / systemd timer / built-in scheduler)
- Configuration format (env vars only vs. a config file)
- `Summarizer.summarize()` signature: batch (`list[Article] -> list[Summary]`)
  vs. per-article (`Article -> Summary`) — not yet finalized
- Facebook as a feed source — deferred; not part of MVP
