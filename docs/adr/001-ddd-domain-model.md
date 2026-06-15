# ADR 001: Apply DDD Principles to the Domain Layer

**Status:** Accepted

## Context

The project uses Clean Architecture / Hexagonal Architecture as its structural
principle. That determines *where* code lives (domain, use_cases, adapters)
but says nothing about *how* to design the objects inside `domain/`.

The simplest approach would be plain dataclasses with no methods — data bags
passed between layers. This is common in Python projects and easy to start
with. However, it tends to push domain logic into use cases or adapters over
time, because there is no obvious home for it on the entity itself.

## Decision

The domain layer follows DDD (Domain-Driven Design) principles:

- **Entities** are domain objects with identity and behavior. Methods that
  enforce domain rules (predicates, validation, derived values) belong on the
  entity, not in the use case.
- **Value objects** are immutable, identity-free data. Two value objects with
  the same fields are equal. They are frozen dataclasses with no behavior
  beyond what their fields express.
- **Domain services** encapsulate business logic that spans multiple entities
  and has no natural home on a single one. They are added only when a
  concrete rule emerges — never speculatively.

Applying this to the current domain objects:

- `Article` is an **entity**. It has identity (a URL) and should carry
  behavior: domain predicates such as checking recency or whether content is
  present belong here.
- `Summary` is a **value object**. It is the immutable output of the
  summarization step and has no behavior. It lives in `domain/` because the
  `Publisher` port contract depends on its shape — moving it outside domain
  would break the dependency direction.

## Consequences

- Domain logic stays in `domain/` and does not drift into use cases or
  adapters. The boundary checklist in `architecture.md` includes a check for
  this.
- Entities must not remain plain data bags. When a domain rule is identified
  it must be added as a method on the relevant entity or domain service,
  not handled inline in the use case.
- There is a small upfront design cost: each new domain concept must be
  classified as entity or value object before being implemented.
- The domain layer remains framework-free and easy to unit test with fakes,
  consistent with the TDD workflow in `CLAUDE.md`.
