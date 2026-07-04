import json
from datetime import datetime

from feed_summarize.domain.article import Article
from feed_summarize.domain.digest import Digest
from feed_summarize.domain.interfaces import ArticleSource, Publisher
from feed_summarize.domain.summarizer import Summarizer
from feed_summarize.use_cases.summarize import SummarizeUseCase


def make_article(content: str, title: str = "Title", source: str = "Feed") -> Article:
    return Article(
        title=title,
        content=content,
        url="https://example.com",
        published_at=datetime(2026, 6, 15, 9, 0, 0),
        source=source,
    )


def make_digest_response(articles: list[Article]) -> str:
    key_points = [
        {
            "title": a.title,
            "description": "summary",
            "sources": [f"{a.source}|{a.title}|{a.url}"],
        }
        for a in articles
    ]
    return json.dumps(
        {
            "overall_summary": "Overview.",
            "key_points": key_points,
            "watch_worthy": "Watch.",
        },
        ensure_ascii=False,
    )


class FakeArticleSource(ArticleSource):
    def __init__(self, articles: list[Article]):
        self._articles = articles

    def fetch_unread(self) -> list[Article]:
        return self._articles


class FakeLLMClient:
    def __init__(self, articles: list[Article]):
        self._response = make_digest_response(articles)

    def complete(self, prompt: str, *, system: str = "") -> str:
        return self._response


class FakePublisher(Publisher):
    def __init__(self):
        self.received: Digest | None = None

    def publish(self, digest: Digest) -> None:
        self.received = digest


def make_use_case(articles: list[Article]) -> tuple[SummarizeUseCase, FakePublisher]:
    publisher = FakePublisher()
    use_case = SummarizeUseCase(
        article_source=FakeArticleSource(articles),
        summarizer=Summarizer(client=FakeLLMClient(articles)),
        publisher=publisher,
    )
    return use_case, publisher


class TestSummarizeUseCase:
    def test_full_flow_publishes_digest(self):
        article = make_article("Good content.", title="AI News")
        use_case, publisher = make_use_case([article])

        use_case.execute()

        assert isinstance(publisher.received, Digest)
        assert len(publisher.received.key_points) == 1
        assert publisher.received.key_points[0].title == "AI News"

    def test_filters_unsummarizable_articles_before_summarizer(self):
        good = make_article("Good content.", title="Good")
        empty = make_article("", title="Empty")
        publisher = FakePublisher()

        use_case = SummarizeUseCase(
            article_source=FakeArticleSource([good, empty]),
            summarizer=Summarizer(client=FakeLLMClient([good])),
            publisher=publisher,
        )
        use_case.execute()

        assert publisher.received is not None
        titles = [kp.title for kp in publisher.received.key_points]
        assert "Good" in titles
        assert "Empty" not in titles

    def test_no_qualifying_articles_publishes_empty_digest(self):
        use_case, publisher = make_use_case([])

        use_case.execute()

        assert isinstance(publisher.received, Digest)
        assert publisher.received.overall_summary == ""
        assert publisher.received.key_points == ()
