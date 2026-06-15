from abc import ABC, abstractmethod

from feed_summarize.domain.article import Article
from feed_summarize.domain.summary import Summary


class ArticleSource(ABC):
    """Port for fetching articles from an external feed source."""

    @abstractmethod
    def fetch_unread(self) -> list[Article]: ...


class Summarizer(ABC):
    """Port for summarizing a list of articles into summaries."""

    @abstractmethod
    def summarize(self, articles: list[Article]) -> list[Summary]: ...


class Publisher(ABC):
    """Port for publishing summaries to a notification channel."""

    @abstractmethod
    def publish(self, summaries: list[Summary]) -> None: ...
