from feed_summarize.domain.article import Article


class SummarizationService:
    """Domain service that decides which articles qualify for summarization."""

    def filter_summarizable(self, articles: list[Article]) -> list[Article]:
        return [a for a in articles if a.is_summarizable()]
