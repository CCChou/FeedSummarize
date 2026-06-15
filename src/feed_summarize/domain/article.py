from dataclasses import dataclass
from datetime import datetime


@dataclass
class Article:
    """A piece of content fetched from a feed source."""

    title: str
    content: str
    url: str
    published_at: datetime
    source: str

    def is_summarizable(self) -> bool:
        """Return True if this article has content worth sending to the summarizer."""
        return bool(self.content and self.content.strip())
