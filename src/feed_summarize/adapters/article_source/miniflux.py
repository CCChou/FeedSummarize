from datetime import UTC, datetime

import httpx

from feed_summarize.domain.article import Article
from feed_summarize.domain.interfaces import ArticleSource


def _parse_published_at(value: str) -> datetime:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt.astimezone(UTC)


def _map_entry(entry: dict) -> Article:
    return Article(
        title=entry["title"],
        content=entry["content"],
        url=entry["url"],
        published_at=_parse_published_at(entry["published_at"]),
        source=entry["feed"]["title"],
    )


class MinifluxArticleSource(ArticleSource):
    """Fetches unread articles from a Miniflux instance."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        client: httpx.Client | None = None,
    ) -> None:
        self._client = client or httpx.Client(
            base_url=base_url.rstrip("/"),
            headers={"X-Auth-Token": api_key},
        )

    def fetch_unread(self) -> list[Article]:
        try:
            response = self._client.get("/v1/entries", params={"status": "unread"})
            response.raise_for_status()
            return [_map_entry(e) for e in response.json()["entries"]]
        except Exception as exc:
            raise RuntimeError(
                f"Failed to fetch articles from Miniflux: {exc}"
            ) from exc
