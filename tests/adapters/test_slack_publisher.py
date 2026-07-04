from unittest.mock import Mock

import pytest

from feed_summarize.adapters.publisher.slack import SlackPublisher
from feed_summarize.domain.digest import Digest, KeyPoint

WEBHOOK_URL = "https://hooks.slack.com/test"


def make_key_point(
    title: str = "重點標題",
    description: str = "重點說明。",
    sources: tuple[str, ...] = ("Feed|Article|https://example.com",),
) -> KeyPoint:
    return KeyPoint(title=title, description=description, sources=sources)


def make_digest(
    overall: str = "整體概述。",
    key_points: tuple[KeyPoint, ...] | None = None,
    watch: str = "值得關注的趨勢。",
) -> Digest:
    if key_points is None:
        key_points = (make_key_point(),)
    return Digest(overall_summary=overall, key_points=key_points, watch_worthy=watch)


def make_publisher(client: Mock) -> SlackPublisher:
    return SlackPublisher(webhook_url=WEBHOOK_URL, client=client)


class TestSlackPublisher:
    def test_posts_to_webhook(self):
        client = Mock()
        client.post.return_value = Mock(raise_for_status=Mock())

        make_publisher(client).publish(make_digest())

        client.post.assert_called_once()

    def test_message_contains_overall_summary(self):
        client = Mock()
        client.post.return_value = Mock(raise_for_status=Mock())

        make_publisher(client).publish(make_digest(overall="今天的新聞很精彩。"))

        payload = client.post.call_args.kwargs["json"]
        assert "今天的新聞很精彩。" in str(payload)

    def test_message_contains_key_point_title_and_description(self):
        client = Mock()
        client.post.return_value = Mock(raise_for_status=Mock())
        kp = make_key_point(title="AI 突破", description="OpenAI 發布新模型。")

        make_publisher(client).publish(make_digest(key_points=(kp,)))

        payload = client.post.call_args.kwargs["json"]
        assert "AI 突破" in str(payload)
        assert "OpenAI 發布新模型。" in str(payload)

    def test_message_contains_source_as_hyperlink(self):
        client = Mock()
        client.post.return_value = Mock(raise_for_status=Mock())
        kp = make_key_point(sources=("TechCrunch|Big News|https://tc.com/big",))

        make_publisher(client).publish(make_digest(key_points=(kp,)))

        payload = client.post.call_args.kwargs["json"]
        assert "https://tc.com/big" in str(payload)
        assert "TechCrunch" in str(payload)

    def test_message_contains_watch_worthy(self):
        client = Mock()
        client.post.return_value = Mock(raise_for_status=Mock())

        make_publisher(client).publish(make_digest(watch="值得追蹤的發展。"))

        payload = client.post.call_args.kwargs["json"]
        assert "值得追蹤的發展。" in str(payload)

    def test_does_nothing_when_digest_is_empty(self):
        client = Mock()

        make_publisher(client).publish(
            Digest(overall_summary="", key_points=(), watch_worthy="")
        )

        client.post.assert_not_called()

    def test_raises_on_http_error(self):
        client = Mock()
        client.post.side_effect = Exception("timeout")

        with pytest.raises(RuntimeError):
            make_publisher(client).publish(make_digest())
