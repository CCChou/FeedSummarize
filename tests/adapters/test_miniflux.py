from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from feed_summarize.adapters.article_source.miniflux import MinifluxArticleSource


def make_entry(**overrides) -> dict:
    defaults = {
        "title": "Test Article",
        "url": "https://example.com/article",
        "content": "Some content.",
        "published_at": "2026-06-15T09:00:00Z",
        "feed": {"title": "Test Feed"},
    }
    return {**defaults, **overrides}


def make_source(mock_client) -> MinifluxArticleSource:
    return MinifluxArticleSource(
        base_url="http://localhost:8080",
        api_key="test-key",
        client=mock_client,
    )


def mock_client_returning(entries: list[dict]) -> Mock:
    response = Mock()
    response.raise_for_status = Mock()
    response.json.return_value = {"entries": entries}
    client = Mock()
    client.get.return_value = response
    return client


class TestFetchUnread:
    def test_maps_entry_to_article(self):
        client = mock_client_returning([make_entry()])
        articles = make_source(client).fetch_unread()

        assert len(articles) == 1
        assert articles[0].title == "Test Article"
        assert articles[0].url == "https://example.com/article"
        assert articles[0].content == "Some content."
        assert articles[0].source == "Test Feed"
        assert articles[0].published_at == datetime(2026, 6, 15, 9, 0, 0, tzinfo=UTC)

    def test_calls_correct_endpoint(self):
        client = mock_client_returning([])
        make_source(client).fetch_unread()

        client.get.assert_called_once_with(
            "/v1/entries", params={"status": "unread", "limit": 30}
        )

    def test_returns_empty_list_when_no_entries(self):
        client = mock_client_returning([])
        assert make_source(client).fetch_unread() == []

    def test_raises_on_http_error(self):
        client = Mock()
        client.get.side_effect = Exception("connection refused")

        with pytest.raises(RuntimeError):
            make_source(client).fetch_unread()
