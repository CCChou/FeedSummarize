import json

from feed_summarize.adapters.summarizer._client import LLMClient
from feed_summarize.domain.article import Article
from feed_summarize.domain.interfaces import Summarizer
from feed_summarize.domain.summary import Summary

_CONTENT_LIMIT = 1000


def _build_batch_prompt(articles: list[Article]) -> str:
    articles_text = "\n\n".join(
        f"[{i + 1}] Title: {a.title}\nURL: {a.url}\n\n{a.content[:_CONTENT_LIMIT]}"
        for i, a in enumerate(articles)
    )
    return (
        "Summarize each article below in 2-3 sentences.\n\n"
        "Return a JSON array with one object per article, in the same order:\n"
        '[{"title": "...", "summary": "...", "url": "..."}]\n\n'
        "Return only the JSON array, no extra text.\n\n"
        f"Articles:\n\n{articles_text}"
    )


def _parse_response(response: str) -> list[Summary]:
    try:
        items = json.loads(response)
        return [
            Summary(title=item["title"], summary=item["summary"], url=item["url"])
            for item in items
        ]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise RuntimeError(f"Failed to parse LLM response: {exc}") from exc


class LLMSummarizer(Summarizer):
    """Summarizes a batch of articles with a single LLM call."""

    def __init__(self, client: LLMClient) -> None:
        self._client = client

    def summarize(self, articles: list[Article]) -> list[Summary]:
        if not articles:
            return []
        response = self._client.complete(_build_batch_prompt(articles))
        return _parse_response(response)
