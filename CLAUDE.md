# CLAUDE.md

This file provides core guidance for Claude (or any AI coding agent) working
on this project. Details are split into `docs/`; this file is the index and
the set of rules that must be followed on every task.

## Project Overview

A personal RSS reader intended to replace Feedly, with an added daily
summarization feature. Core value: fetch articles from subscribed feeds,
generate summaries via an LLM, and push them to a notification channel of
the user's choice.


## Tech Stack

- Python 3.12+
- Package management: `uv`, dependencies in `pyproject.toml`
- Testing: `pytest`
- Linting/formatting: `ruff`
- HTTP client (for adapters): `httpx`

## Architecture Rules (must follow)

Clean Architecture / Hexagonal Architecture. Full details in
`docs/architecture.md` and directory layout in `docs/project-layout.md`.

**Hard rules:**

- `domain/` and `use_cases/` MUST NOT import any third-party package (no LLM
  SDKs, no HTTP clients, no framework code) — standard library only
- External dependencies go through a Port defined in `domain/interfaces.py`;
  ports are `ArticleSource`, `LLMClient`, and `Publisher`, with concrete
  implementations in `adapters/`
- `Summarizer` is a **domain service** (`domain/summarizer.py`), not a port
  — it owns the prompt and all summarisation business logic, and calls
  `LLMClient` internally
- Before adding a feature, check whether it fits the
  `ArticleSource -> Summarizer -> Publisher` boundary. If it doesn't, raise
  it in conversation before proceeding.
- Summarisation logic (prompt text, selection rules, response parsing) must
  live in `domain/summarizer.py`, never in an adapter

## TDD Workflow (must follow)

This project is developed test-first. For every change:

1. Write a failing test first (red)
2. Write the minimum code to make it pass (green)
3. Refactor while keeping tests green

Rules:

- `use_cases` and `domain` logic: write unit tests using simple fake
  implementations of Ports — no mocking frameworks
- `adapters`: write tests that verify the adapter satisfies its Port's
  contract; use mocks/fixtures for the external service only
- Do not write implementation code before there is a failing test for it,
  unless explicitly told otherwise (e.g. throwaway exploration scripts)
- Before considering a task complete, run:
  - the full test suite (`pytest`)
  - `ruff check`
  - `ruff format --check`

## Detailed Documentation

- `docs/project-layout.md` — directory structure and responsibilities of
  each layer
- `docs/architecture.md` — component design, data flow, Port definitions,
  naming rationale, open design questions
- `docs/conventions.md` — naming, typing, linting, error handling, testing
  conventions
- `docs/adr/` — architecture decision records

## Notes for AI Agents

- Read the relevant `docs/*.md` before writing code; do not assume
  architecture details not documented here
- If a request conflicts with the rules above, raise it in conversation
  instead of silently working around it
- This is a solo personal project — avoid over-engineering beyond what
  Clean Architecture + TDD require, but do not skip either, since both are
  deliberate learning goals of this project