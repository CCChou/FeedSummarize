from unittest.mock import Mock

import pytest

from feed_summarize.adapters.publisher.slack import SlackPublisher
from feed_summarize.domain.summary import Summary

WEBHOOK_URL = "https://hooks.slack.com/test"


def make_summary(title: str = "Title", summary: str = "Summary.") -> Summary:
    return Summary(title=title, summary=summary, url="https://example.com")


def make_publisher(client: Mock) -> SlackPublisher:
    return SlackPublisher(webhook_url=WEBHOOK_URL, client=client)


class TestSlackPublisher:
    def test_posts_to_webhook(self):
        client = Mock()
        client.post.return_value = Mock(raise_for_status=Mock())

        make_publisher(client).publish([make_summary()])

        client.post.assert_called_once()

    def test_message_contains_summary_title_and_text(self):
        client = Mock()
        client.post.return_value = Mock(raise_for_status=Mock())

        make_publisher(client).publish(
            [make_summary(title="My Article", summary="Great read.")]
        )

        payload = client.post.call_args.kwargs["json"]
        assert "My Article" in str(payload)
        assert "Great read." in str(payload)

    def test_does_nothing_when_no_summaries(self):
        client = Mock()

        make_publisher(client).publish([])

        client.post.assert_not_called()

    def test_raises_on_http_error(self):
        client = Mock()
        client.post.side_effect = Exception("timeout")

        with pytest.raises(RuntimeError):
            make_publisher(client).publish([make_summary()])
