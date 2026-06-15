# ADR 002: Adapters Depend on Domain, Not on Use Cases

**Status:** Accepted

## Context

An early version of the architecture diagram showed a linear dependency chain:

```
adapters  -->  use_cases  -->  domain
```

This implied that adapters import from `use_cases`, which is incorrect and
would create unnecessary coupling. The question is: what does an adapter
actually need to depend on?

## Decision

Driven adapters depend on `domain` only — not on `use_cases`.

```
main.py ──► use_cases ──► domain
   │                        ▲
   └──────► adapters ───────┘
```

The adapters in this project (`MinifluxArticleSource`, `LLMSummarizer`,
`SlackPublisher`) are *driven* adapters — the application calls them, not
the other way around. Their only contract is the port interface defined in
`domain/interfaces.py`. They need to know about domain entities (`Article`,
`Summary`) to implement that contract, but they have no reason to import a
use case.

`main.py` is the composition root. It is the only module that knows about
all layers and is responsible for instantiating adapters and injecting them
into use cases.

If a *driving* adapter is added in the future (e.g. a CLI command or an
HTTP endpoint that triggers a run), that adapter would depend on `use_cases`
because it initiates application behaviour rather than responding to it.

## Consequences

- Adapters are decoupled from orchestration logic. Swapping an adapter
  (e.g. replacing `LLMSummarizer` with a different provider) requires no
  knowledge of how the use case sequences calls.
- `main.py` is the single place where all wiring happens, making it easy to
  see the full composition of the application at a glance.
- The distinction between driven and driving adapters must be kept in mind
  when adding new adapters. Driving adapters (future) are the only ones
  that legitimately import from `use_cases`.
