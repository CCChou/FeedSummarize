from abc import ABC, abstractmethod
from typing import Protocol

from feed_summarize.domain.article import Article
from feed_summarize.domain.digest import Digest


class ArticleSource(ABC):
    """Port for fetching articles from an external feed source."""

    @abstractmethod
    def fetch_unread(self) -> list[Article]: ...


class LLMClient(Protocol):
    """Port for sending a prompt to an LLM and returning the text response.
    This is the swappable boundary for LLM providers."""

    def complete(self, prompt: str, *, system: str = "") -> str: ...


class Publisher(ABC):
    """Port for publishing a digest to a notification channel."""

    @abstractmethod
    def publish(self, digest: Digest) -> None: ...
