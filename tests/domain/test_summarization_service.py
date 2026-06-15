from datetime import datetime

from feed_summarize.domain.article import Article
from feed_summarize.domain.summarization_service import SummarizationService


def make_article(content: str) -> Article:
    return Article(
        title="Title",
        content=content,
        url="https://example.com",
        published_at=datetime(2026, 6, 15, 9, 0, 0),
        source="Feed",
    )


class TestFilterSummarizable:
    def setup_method(self):
        self.service = SummarizationService()

    def test_returns_articles_with_content(self):
        articles = [make_article("Good content.")]
        assert self.service.filter_summarizable(articles) == articles

    def test_excludes_articles_without_content(self):
        articles = [make_article("")]
        assert self.service.filter_summarizable(articles) == []

    def test_filters_mixed_list(self):
        good = make_article("Good content.")
        empty = make_article("")
        result = self.service.filter_summarizable([good, empty])
        assert result == [good]

    def test_returns_empty_list_when_no_articles(self):
        assert self.service.filter_summarizable([]) == []
