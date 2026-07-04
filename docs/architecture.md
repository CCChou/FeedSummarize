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

The current adapters (`MinifluxArticleSource`, `OpenAICompatibleClient`,
`SlackPublisher`) are all *driven* adapters — they are called by the
application, not the other way around. If a *driving* adapter is added in the
future (e.g. a CLI command or HTTP endpoint that triggers a run), that adapter
would depend on `use_cases`.

## Data Flow

```
┌────────────────┐    ┌────────────┐    ┌─────────────┐
│  ArticleSource │ -> │ Summarizer │ -> │  Publisher  │
└────────────────┘    └────────────┘    └─────────────┘
    (adapter)          (domain svc)        (adapter)
         \                   |                  /
          \                  ▼                 /
           \           SummarizeUseCase       /
            \__________ (use case) __________/
```

| Concept | Layer | Notes |
|---|---|---|
| Article fetching | `domain` + `adapters/article_source` | Article entity; adapter fetches from Miniflux |
| Summarization | `domain` | `Summarizer` domain service owns prompt and business rules; calls `LLMClient` port |
| LLM transport | `adapters/llm` | Implements `LLMClient` port; one class per provider |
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

### `Summarizer` — Domain Service (`domain/summarizer.py`)

This project is LLM-native: the variation to design for is which LLM
provider, not LLM vs. something else. Therefore `Summarizer` is a domain
service — not a port — and owns all summarisation business logic:

- Prompt construction (system prompt + user prompt)
- Selection rules: pick the top N most newsworthy articles, skip duplicates
  and low-signal content
- Response parsing: map LLM JSON output back to `Summary` value objects

`Summarizer` depends on `LLMClient` (a domain port) for the actual API call.
It receives a concrete `LLMClient` implementation at construction time,
wired in `main.py`.

### Domain Service — `SummarizationService`

`SummarizationService` handles domain rules about which articles qualify for
summarization (e.g. content must be present). Add new eligibility rules here,
not in the use case.

## Ports (`domain/interfaces.py`)

Port interfaces define the contracts that adapters must satisfy. All ports
live in a single `interfaces.py` file. Split only if the file becomes hard
to scan.

- `ArticleSource` — fetches unread articles from an external feed source
- `LLMClient` — sends a prompt to an LLM and returns the text response;
  the swappable boundary for LLM providers (Groq, Anthropic, Ollama, etc.)
- `Publisher` — receives summaries and pushes them to a notification channel

`Summarizer` is **not** a port. It is a domain service (`domain/summarizer.py`)
that owns the summarisation business logic and calls `LLMClient` internally.

## Use Case (`use_cases/summarize.py`)

`SummarizeUseCase` is a pure orchestrator. It sequences calls to the three
ports and nothing else. Domain logic must not accumulate here — if logic
belongs to an entity, value object, or domain service, it goes there instead.

The concrete adapter implementations are chosen at composition time in
`main.py` and injected into the use case. The use case has no knowledge of
which implementations are wired in.

## Naming Reference

| Concept | Port / Service | Implementation(s) |
|---|---|---|
| Article fetching | `ArticleSource` (port) | `MinifluxArticleSource` |
| LLM transport | `LLMClient` (port) | `OpenAICompatibleClient` |
| Summarization | `Summarizer` (domain service) | — (not swappable) |
| Publishing | `Publisher` (port) | `SlackPublisher`, `MailPublisher`, `LinePublisher` |

Naming rationale:
- `ArticleSource` over `ArticleRepository`: read-only access to external
  data, not a persisted aggregate — "Source" fits `fetch_unread()` better
  than Repository-style semantics.
- No `Port` suffix on interfaces: the `ABC` base class signals "interface";
  concrete implementations are distinguished by a technology prefix.
- `Publisher` not `SummaryPublisher`: multiple *channels* are expected
  (Mail/Slack/Line), not multiple *purposes* of publishing.
- `LLMClient` not `SummarizerClient`: the port is a generic LLM transport;
  the summarisation logic lives in the domain service, not the client.

## Boundary Checklist

Before adding or changing code, ask:

1. If the LLM provider needs to be swapped, how many files change? Expected:
   only a new/changed file under `adapters/llm/` plus wiring in `main.py`.
2. Does `domain/` or `use_cases/` contain `import openai`, `import httpx`,
   or similar? If yes, the boundary is broken.
3. Does the new adapter correspond to an explicit port in `interfaces.py`?
   If not, define the port first.
4. Is new logic going into the use case? Ask whether it is domain logic
   (entity behavior, value object invariant, or domain service rule) instead.
5. Is new summarisation logic going into `adapters/llm/`? It belongs in
   `domain/summarizer.py` — the adapter is transport only.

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
- Facebook as a feed source — deferred; not part of MVP
