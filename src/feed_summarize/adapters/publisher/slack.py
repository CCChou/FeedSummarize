import httpx

from feed_summarize.domain.interfaces import Publisher
from feed_summarize.domain.summary import Summary


def _build_payload(summaries: list[Summary]) -> dict:
    entries = "\n\n".join(f"*<{s.url}|{s.title}>*\n{s.summary}" for s in summaries)
    return {"text": entries}


class SlackPublisher(Publisher):
    """Publishes summaries to a Slack channel via an incoming webhook."""

    def __init__(
        self,
        webhook_url: str,
        client: httpx.Client | None = None,
    ) -> None:
        self._webhook_url = webhook_url
        self._client = client or httpx.Client()

    def publish(self, summaries: list[Summary]) -> None:
        if not summaries:
            return
        try:
            response = self._client.post(
                self._webhook_url, json=_build_payload(summaries)
            )
            response.raise_for_status()
        except Exception as exc:
            raise RuntimeError(f"Failed to publish to Slack: {exc}") from exc
