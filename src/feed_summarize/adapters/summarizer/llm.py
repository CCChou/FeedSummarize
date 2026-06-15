from feed_summarize.adapters.summarizer._client import LLMClient
from feed_summarize.domain.article import Article
from feed_summarize.domain.interfaces import Summarizer
from feed_summarize.domain.summary import Summary


def _build_prompt(article: Article) -> str:
    return (
        f"Summarize the following article in 2-3 sentences.\n\n"
        f"Title: {article.title}\n\n"
        f"{article.content}"
    )


class LLMSummarizer(Summarizer):
    """Summarizes articles by sending each one to an LLM."""

    def __init__(self, client: LLMClient) -> None:
        self._client = client

    def summarize(self, articles: list[Article]) -> list[Summary]:
        return [
            Summary(
                title=article.title,
                summary=self._client.complete(_build_prompt(article)),
                url=article.url,
            )
            for article in articles
        ]
