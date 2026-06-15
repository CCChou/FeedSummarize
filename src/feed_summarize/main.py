import os

from feed_summarize.adapters.article_source.miniflux import MinifluxArticleSource
from feed_summarize.adapters.publisher.slack import SlackPublisher
from feed_summarize.adapters.summarizer._client import (
    GROQ_BASE_URL,
    OpenAICompatibleClient,
)
from feed_summarize.adapters.summarizer.llm import LLMSummarizer
from feed_summarize.use_cases.summarize import SummarizeUseCase


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def main() -> None:
    article_source = MinifluxArticleSource(
        base_url=_require_env("MINIFLUX_BASE_URL"),
        api_key=_require_env("MINIFLUX_API_KEY"),
        max_articles=int(os.environ.get("MINIFLUX_MAX_ARTICLES", "30")),
        verify_ssl=os.environ.get("MINIFLUX_VERIFY_SSL", "true").lower() != "false",
    )

    llm_client = OpenAICompatibleClient(
        api_key=_require_env("LLM_API_KEY"),
        base_url=os.environ.get("LLM_BASE_URL", GROQ_BASE_URL),
        model=os.environ.get("LLM_MODEL", "llama-3.3-70b-versatile"),
    )

    publisher = SlackPublisher(
        webhook_url=_require_env("SLACK_WEBHOOK_URL"),
    )

    SummarizeUseCase(
        article_source=article_source,
        summarizer=LLMSummarizer(client=llm_client),
        publisher=publisher,
    ).execute()


if __name__ == "__main__":
    main()
