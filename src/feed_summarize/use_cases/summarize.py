from feed_summarize.domain.interfaces import ArticleSource, Publisher
from feed_summarize.domain.summarization_service import SummarizationService
from feed_summarize.domain.summarizer import Summarizer


class SummarizeUseCase:
    """Orchestrates fetching, filtering, summarizing, and publishing articles."""

    def __init__(
        self,
        article_source: ArticleSource,
        summarizer: Summarizer,
        publisher: Publisher,
    ) -> None:
        self._article_source = article_source
        self._summarizer = summarizer
        self._publisher = publisher
        self._summarization_service = SummarizationService()

    def execute(self) -> None:
        articles = self._article_source.fetch_unread()
        to_summarize = self._summarization_service.filter_summarizable(articles)
        digest = self._summarizer.summarize(to_summarize)
        self._publisher.publish(digest)
