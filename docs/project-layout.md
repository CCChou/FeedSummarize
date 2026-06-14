news-summarizer/
├── CLAUDE.md
├── pyproject.toml
├── docs/
│   ├── project-layout.md     # this file
│   ├── architecture.md       # component design, data flow, ports
│   ├── conventions.md        # naming, typing, error handling, testing
│   └── adr/                  # architecture decision records
├── deploy/
│   ├── docker-compose.yml    # external services (e.g. Miniflux)
│   └── .env.example           # config template for deploy/docker-compose.yml
├── src/
│   └── news_summarizer/
│       ├── __init__.py
│       ├── domain/
│       │   ├── __init__.py    # exports: Article, Summary, ArticleSource,
│       │   │                  # Summarizer, Publisher
│       │   ├── entities.py    # Article, Summary (dataclasses)
│       │   └── ports.py        # ArticleSource, Summarizer, Publisher (ABCs)
│       ├── use_cases/
│       │   ├── __init__.py     # exports: SummarizeUseCase
│       │   └── summarize.py    # SummarizeUseCase
│       ├── adapters/
│       │   ├── article_source/
│       │   │   ├── __init__.py # exports: MinifluxArticleSource
│       │   │   └── miniflux.py
│       │   ├── summarizer/
│       │   │   ├── __init__.py # exports: LLMSummarizer
│       │   │   └── llm.py
│       │   └── publisher/
│       │       ├── __init__.py # exports: SlackPublisher, MailPublisher,
│       │       │               # LinePublisher
│       │       ├── slack.py
│       │       ├── mail.py
│       │       └── line.py
│       └── main.py             # composition root: wiring + entry point
└── tests/
    ├── domain/
    ├── use_cases/
    └── adapters/