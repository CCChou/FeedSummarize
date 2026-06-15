import os

from feed_summarize.adapters.article_source.miniflux import MinifluxArticleSource
from feed_summarize.adapters.publisher.slack import SlackPublisher
from feed_summarize.adapters.summarizer._client import GeminiClient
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
    )

    llm_client = GeminiClient(
        api_key=_require_env("GEMINI_API_KEY"),
        model=os.environ.get("GEMINI_MODEL", "gemini-2.0-flash"),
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
