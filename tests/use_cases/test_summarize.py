from datetime import datetime

from feed_summarize.domain.article import Article
from feed_summarize.domain.interfaces import ArticleSource, Publisher, Summarizer
from feed_summarize.domain.summary import Summary
from feed_summarize.use_cases.summarize import SummarizeUseCase


def make_article(content: str, title: str = "Title") -> Article:
    return Article(
        title=title,
        content=content,
        url="https://example.com",
        published_at=datetime(2026, 6, 15, 9, 0, 0),
        source="Feed",
    )


class FakeArticleSource(ArticleSource):
    def __init__(self, articles: list[Article]):
        self._articles = articles

    def fetch_unread(self) -> list[Article]:
        return self._articles


class FakeSummarizer(Summarizer):
    def __init__(self):
        self.received: list[Article] = []

    def summarize(self, articles: list[Article]) -> list[Summary]:
        self.received = articles
        return [Summary(title=a.title, summary="summary", url=a.url) for a in articles]


class FakePublisher(Publisher):
    def __init__(self):
        self.received: list[Summary] = []

    def publish(self, summaries: list[Summary]) -> None:
        self.received = summaries


class TestSummarizeUseCase:
    def test_full_flow_publishes_summaries(self):
        article = make_article("Good content.")
        source = FakeArticleSource([article])
        summarizer = FakeSummarizer()
        publisher = FakePublisher()

        SummarizeUseCase(source, summarizer, publisher).execute()

        assert len(publisher.received) == 1
        assert publisher.received[0].title == "Title"

    def test_filters_unsummarizable_articles_before_summarizer(self):
        good = make_article("Good content.", title="Good")
        empty = make_article("", title="Empty")
        source = FakeArticleSource([good, empty])
        summarizer = FakeSummarizer()
        publisher = FakePublisher()

        SummarizeUseCase(source, summarizer, publisher).execute()

        assert summarizer.received == [good]

    def test_no_qualifying_articles_publishes_nothing(self):
        source = FakeArticleSource([make_article("")])
        summarizer = FakeSummarizer()
        publisher = FakePublisher()

        SummarizeUseCase(source, summarizer, publisher).execute()

        assert publisher.received == []
