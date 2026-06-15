from datetime import datetime

from feed_summarize.domain.article import Article


def make_article(**overrides) -> Article:
    defaults = dict(
        title="Test Title",
        content="Some article content.",
        url="https://example.com/article",
        published_at=datetime(2026, 6, 15, 9, 0, 0),
        source="Test Feed",
    )
    return Article(**{**defaults, **overrides})


class TestIsSummarizable:
    def test_returns_true_when_content_is_present(self):
        article = make_article(content="Some meaningful content.")
        assert article.is_summarizable() is True

    def test_returns_false_when_content_is_empty(self):
        article = make_article(content="")
        assert article.is_summarizable() is False

    def test_returns_false_when_content_is_whitespace_only(self):
        article = make_article(content="   \n\t  ")
        assert article.is_summarizable() is False
