import json
from datetime import datetime

import pytest

from feed_summarize.domain.article import Article
from feed_summarize.domain.digest import Digest, KeyPoint
from feed_summarize.domain.summarizer import Summarizer


def make_article(
    title: str = "Title", content: str = "Content.", source: str = "Feed"
) -> Article:
    return Article(
        title=title,
        content=content,
        url=f"https://example.com/{title.lower().replace(' ', '-')}",
        published_at=datetime(2026, 6, 15, 9, 0, 0),
        source=source,
    )


class FakeLLMClient:
    def __init__(self, response: str):
        self._response = response
        self.calls: list[dict] = []

    def complete(self, prompt: str, *, system: str = "") -> str:
        self.calls.append({"prompt": prompt, "system": system})
        return self._response


def make_digest_response(
    overall: str = "Overview.",
    key_points: list[dict] | None = None,
    watch: str = "Watch this.",
) -> str:
    if key_points is None:
        key_points = [
            {
                "title": "Point A",
                "description": "Desc A.",
                "sources": ["Feed|Article A|https://example.com/a"],
            }
        ]
    return json.dumps(
        {"overall_summary": overall, "key_points": key_points, "watch_worthy": watch},
        ensure_ascii=False,
    )


class TestSummarizer:
    def test_makes_single_llm_call(self):
        client = FakeLLMClient(make_digest_response())

        Summarizer(client=client).summarize([make_article("A"), make_article("B")])

        assert len(client.calls) == 1

    def test_prompt_includes_article_content_and_source(self):
        client = FakeLLMClient(make_digest_response())

        Summarizer(client=client).summarize(
            [make_article("A", "Detail about A.", "TechCrunch")]
        )

        prompt = client.calls[0]["prompt"]
        assert "Detail about A." in prompt
        assert "TechCrunch" in prompt

    def test_articles_passed_as_json(self):
        client = FakeLLMClient(make_digest_response())

        Summarizer(client=client).summarize([make_article("Hello")])

        prompt = client.calls[0]["prompt"]
        assert "Hello" in prompt
        # prompt should contain JSON-formatted article data
        assert "{" in prompt

    def test_system_prompt_is_passed(self):
        client = FakeLLMClient(make_digest_response())

        Summarizer(client=client).summarize([make_article()])

        assert len(client.calls[0]["system"]) > 0

    def test_returns_digest_with_overall_summary(self):
        overall = "今天的新聞涵蓋 AI 與科技。"
        client = FakeLLMClient(make_digest_response(overall=overall))

        digest = Summarizer(client=client).summarize([make_article()])

        assert isinstance(digest, Digest)
        assert digest.overall_summary == "今天的新聞涵蓋 AI 與科技。"

    def test_returns_digest_with_key_points(self):
        response = make_digest_response(
            key_points=[
                {
                    "title": "重點一",
                    "description": "說明文字。",
                    "sources": ["Feed|Title|https://x.com"],
                }
            ]
        )
        client = FakeLLMClient(response)

        digest = Summarizer(client=client).summarize([make_article()])

        assert len(digest.key_points) == 1
        kp = digest.key_points[0]
        assert isinstance(kp, KeyPoint)
        assert kp.title == "重點一"
        assert kp.description == "說明文字。"
        assert kp.sources == ("Feed|Title|https://x.com",)

    def test_returns_digest_with_watch_worthy(self):
        client = FakeLLMClient(make_digest_response(watch="值得追蹤的趨勢。"))

        digest = Summarizer(client=client).summarize([make_article()])

        assert digest.watch_worthy == "值得追蹤的趨勢。"

    def test_returns_empty_digest_for_no_articles(self):
        client = FakeLLMClient(response="")

        digest = Summarizer(client=client).summarize([])

        assert isinstance(digest, Digest)
        assert digest.overall_summary == ""
        assert digest.key_points == ()
        assert digest.watch_worthy == ""
        assert len(client.calls) == 0

    def test_raises_on_invalid_json(self):
        client = FakeLLMClient(response="not json")

        with pytest.raises(RuntimeError, match="Failed to parse LLM response"):
            Summarizer(client=client).summarize([make_article()])
