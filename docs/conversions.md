# Conventions

This document collects naming, typing, error handling, linting, and testing
conventions. It is expected to grow as the project develops.

## Typing

- All function signatures (parameters and return values) must have type
  annotations.
- `domain.entities` use `@dataclass` with typed fields.

## Naming

- Modules, functions, variables: `snake_case`
- Classes: `PascalCase`
- Interfaces (Ports) are plain `ABC`s with no special suffix (no `Port`),
  e.g. `ArticleSource`, `Summarizer`, `Publisher`. The `ABC` base class
  itself signals "this is an interface".
- Adapter implementations are prefixed with the technology/service they
  wrap, e.g. `MinifluxArticleSource`, `LLMSummarizer`, `SlackPublisher`.

## Module Boundaries

- Each package's `__init__.py` re-exports the names other layers are
  expected to import, using `__all__` (see `docs/project-layout.md` for
  examples).
- Internal helpers not meant to be imported from outside their module use a
  leading underscore (e.g. `_mapper.py`, `_map_entry_to_article`). This is a
  naming convention, not an enforced rule — there is no `import-linter` (or
  similar) check at this stage.

## Linting & Formatting

- `ruff` for linting and formatting (replaces flake8/isort/black).
- Configuration lives in `pyproject.toml`.
- Code must pass `ruff check` and `ruff format --check` before a task is
  considered complete, alongside the test suite (see `CLAUDE.md` TDD
  workflow).

## Error Handling

- `adapters` must catch and translate third-party exceptions (e.g. HTTP
  errors) — third-party exception types must not leak into `use_cases` or
  above.
- Project-specific exceptions (e.g. `SummarizeError`) may be defined in
  `domain` and raised by `use_cases` or `adapters` for the caller to handle.

## Testing

- TDD is mandatory — see `CLAUDE.md` for the workflow.
- `use_cases` and `domain`: unit tests using simple fake implementations of
  Ports, no mocking frameworks.
- `adapters`: tests verify the adapter satisfies its Port's contract; use
  mocks/fixtures for the external service.
- Run the full test suite, `ruff check`, and `ruff format --check` before
  considering any task complete.

## Docstrings & Comments

- Public classes and functions (especially in `domain` and `use_cases`)
  need a short docstring describing purpose.
- Comments should explain *why*, not *what*.

## Commits & Change Records

- Significant architecture decisions get an ADR in `docs/adr/` (background,
  decision, consequences).
- Prefer one logical change per commit.