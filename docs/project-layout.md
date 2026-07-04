# Project Layout

This document describes the folder structure and the responsibility of each
layer. File-level design decisions live in `docs/architecture.md`.

## Directory Structure

```
FeedSummarize/
├── CLAUDE.md
├── pyproject.toml
├── docs/                  # design documents and ADRs
│   └── adr/               # architecture decision records
├── deploy/                # deployment config (docker-compose, env templates)
├── src/
│   └── feed_summarize/
│       ├── domain/        # entities, value objects, ports, domain services
│       ├── use_cases/     # application orchestration logic
│       ├── adapters/      # external integrations
│       │   ├── article_source/
│       │   ├── llm/
│       │   └── publisher/
│       └── main.py        # composition root: wiring and entry point
└── tests/
    ├── domain/
    ├── use_cases/
    └── adapters/
```

## Layer Responsibilities

### `domain/`
The core of the application. Must not import any third-party package.
Contains:
- **Entities** — domain objects with identity and behavior
- **Value objects** — immutable data with no identity
- **Interfaces (ports)** — abstract contracts that adapters must satisfy
  (`ArticleSource`, `LLMClient`, `Publisher`)
- **Domain services** — business logic that spans entities; `Summarizer`
  lives here and owns the prompt and summarisation rules

### `use_cases/`
Application orchestration. Depends only on `domain/`. Contains one use case
per user-facing operation. No business logic — that belongs in `domain/`.

### `adapters/`
Concrete implementations of domain ports. Each subdirectory corresponds to
one port. Adapters may import third-party packages and must translate
third-party exceptions before they reach `use_cases/`.
- `adapters/article_source/` — implements `ArticleSource`
- `adapters/llm/` — implements `LLMClient`; one class per provider
- `adapters/publisher/` — implements `Publisher`

### `tests/`
Mirrors the `src/` structure. Each layer has its own test directory.
See `docs/conventions.md` for testing rules per layer.

### `deploy/`
Infrastructure config for running external services locally (e.g. Miniflux).
Not part of the application source.
