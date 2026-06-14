# Architecture

This document defines component design, data flow, and Port contracts.
See `docs/project-layout.md` for directory structure and
`CLAUDE.md` for the high-level rules that must be followed.

## Dependency Direction

```
adapters  -->  use_cases  -->  domain
(external)     (app logic)     (core, most stable)
```

- `domain` knows nothing about `use_cases` or `adapters`.
- `use_cases` knows only `domain` (entities + ports), never concrete
  adapters.
- `adapters` knows `domain` and `use_cases`, implements ports, and talks to
  the outside world.

## Data Flow

```
┌────────────────┐    ┌────────────┐    ┌─────────────┐
│  ArticleSource │ -> │ Summarizer │ -> │  Publisher   │
└────────────────┘    └────────────┘    └─────────────┘
    (adapter)            (adapter)         (adapter)
         \                   |                  /
          \                  |                 /
           \           SummarizeUseCase       /
            \________________|_______________/
```

| Concept | Layer | Notes |
|---|---|---|
| Article fetching | `domain.entities` + `adapters.article_source` | Article data structure and the source that fetches them (Miniflux) |
| Summarization | `use_cases.summarize` + `domain.ports.Summarizer` + `adapters.summarizer` | Core logic: pass articles to an LLM to produce summaries |
| Publishing | `domain.ports.Publisher` + `adapters.publisher` | Mail / Slack / Line push channels |

## Entities (`domain/entities.py`)

```python
@dataclass
class Article:
    title: str
    content: str
    url: str
    published_at: datetime
    source: str

@dataclass
class Summary:
    title: str
    summary: str
    url: str
```

`source` identifies where the article came from (e.g. a feed name). It is a
domain concept ("where this article came from"), not a technical term tied
to Miniflux or RSS — this keeps `Article` stable if the content source
changes (e.g. Facebook groups in the future).

## Ports (`domain/ports.py`)

```python
class ArticleSource(ABC):
    @abstractmethod
    def fetch_unread(self) -> list[Article]:
        ...

class Summarizer(ABC):
    @abstractmethod
    def summarize(self, articles: list[Article]) -> list[Summary]:
        ...

class Publisher(ABC):
    @abstractmethod
    def publish(self, summaries: list[Summary]) -> None:
        ...
```

## Use Case (`use_cases/summarize.py`)

```python
class SummarizeUseCase:
    def __init__(
        self,
        article_source: ArticleSource,
        summarizer: Summarizer,
        publisher: Publisher,
    ):
        self.article_source = article_source
        self.summarizer = summarizer
        self.publisher = publisher

    def execute(self) -> None:
        articles = self.article_source.fetch_unread()
        summaries = self.summarizer.summarize(articles)
        self.publisher.publish(summaries)
```

The concrete `Publisher` implementation (Mail / Slack / Line) is chosen at
composition time (in `main.py`) and injected into `SummarizeUseCase`. The
use case itself has no knowledge of which channel is configured.

## Naming Reference

| Concept | Interface | Example implementation(s) |
|---|---|---|
| Article fetching | `ArticleSource` | `MinifluxArticleSource` |
| Summarization | `Summarizer` | `LLMSummarizer` |
| Publishing | `Publisher` | `SlackPublisher`, `MailPublisher`, `LinePublisher` |

Naming rationale:

- `ArticleSource` over `ArticleRepository`: this is read-only access to
  external data, not a persisted aggregate owned by this system — "Source"
  fits `fetch_unread()` better than Repository-style `find`/`get`/`save`
  semantics.
- `Summarizer` / `Publisher`: no `Port` suffix. The `ABC` base class itself
  signals "this is an interface"; concrete implementations are
  distinguished by a technology/service prefix (`LLMSummarizer`,
  `SlackPublisher`).
- `Publisher` is not prefixed with `Summary` (e.g. not `SummaryPublisher`)
  because this project expects multiple *channels* (Mail/Slack/Line), not
  multiple *purposes* of publishing.

## Boundary Checklist

Before adding or changing code, ask:

1. If a dependency needs to be swapped (e.g. LLM provider from OpenAI to
   Ollama), how many files change?
   - Expected: only a new/changed file under `adapters/summarizer/`, plus
     wiring in `main.py`.
2. Does `domain/` or `use_cases/` contain `import openai`, `import httpx`,
   or similar?
   - If yes, the boundary is broken and needs refactoring.
3. Does the new adapter correspond to an explicit Port?
   - If not, define the Port first.

## Why This Architecture (vs. a Single Script)

This is a personal learning project. Even at MVP stage, this boundary is
kept deliberately because:

- Facebook as a source, different LLM providers, and new notification
  channels are all expected soon — clear boundaries keep the cost of change
  low.
- `use_cases` and `domain` design may be reused when extending toward an AI
  Agent (e.g. SRE assistant).
- Clean architecture is itself a learning/portfolio goal.

At the same time, avoid over-engineering: no DI framework, no speculative
Ports for features not yet needed, no `import-linter`-style enforcement at
this stage (see `docs/conventions.md`).

## Open Design Questions

- LLM provider choice (OpenAI-compatible API vs. local via Ollama)
- Scheduling mechanism (cron / systemd timer / built-in scheduler)
- Configuration format (env vars only vs. a config file)
- `Summarizer.summarize()` signature: batch (`list[Article] -> list[Summary]`,
  current draft) vs. per-article (`Article -> Summary`) — not yet finalized
- Facebook as a feed source — deferred; not part of MVP