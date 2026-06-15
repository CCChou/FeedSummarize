from datetime import datetime
from unittest.mock import Mock

from feed_summarize.adapters.summarizer.llm import LLMSummarizer
from feed_summarize.domain.article import Article


def make_article(title: str = "Title", content: str = "Content.") -> Article:
    return Article(
        title=title,
        content=content,
        url="https://example.com",
        published_at=datetime(2026, 6, 15, 9, 0, 0),
        source="Feed",
    )


class TestLLMSummarizer:
    def test_returns_one_summary_per_article(self):
        client = Mock()
        client.complete.return_value = "A short summary."
        articles = [make_article("A"), make_article("B")]

        summaries = LLMSummarizer(client=client).summarize(articles)

        assert len(summaries) == 2

    def test_summary_preserves_title_and_url(self):
        client = Mock()
        client.complete.return_value = "A short summary."
        article = make_article(title="My Article")
        article = Article(
            title="My Article",
            content="Content.",
            url="https://example.com/my",
            published_at=datetime(2026, 6, 15, 9, 0, 0),
            source="Feed",
        )

        summaries = LLMSummarizer(client=client).summarize([article])

        assert summaries[0].title == "My Article"
        assert summaries[0].url == "https://example.com/my"

    def test_summary_text_comes_from_llm_client(self):
        client = Mock()
        client.complete.return_value = "LLM generated summary."

        summaries = LLMSummarizer(client=client).summarize([make_article()])

        assert summaries[0].summary == "LLM generated summary."

    def test_prompt_includes_article_content(self):
        client = Mock()
        client.complete.return_value = "summary"
        article = make_article(content="Unique article content.")

        LLMSummarizer(client=client).summarize([article])

        prompt = client.complete.call_args[0][0]
        assert "Unique article content." in prompt

    def test_returns_empty_list_for_no_articles(self):
        client = Mock()
        assert LLMSummarizer(client=client).summarize([]) == []
