import httpx

from feed_summarize.domain.digest import Digest
from feed_summarize.domain.interfaces import Publisher


def _format_source(source: str) -> str:
    """Parse 'feed名稱|文章標題|url' into a Slack hyperlink."""
    parts = source.split("|", 2)
    if len(parts) == 3:
        feed, title, url = parts
        return f"<{url}|{title}> ({feed})"
    return source


def _build_payload(digest: Digest) -> dict:
    lines: list[str] = []

    lines.append("*今日新聞摘要*\n")

    lines.append("*整體概述*")
    lines.append(digest.overall_summary)

    if digest.key_points:
        lines.append("\n*重點摘要*")
        for i, kp in enumerate(digest.key_points, 1):
            lines.append(f"\n*{i}. {kp.title}*")
            lines.append(kp.description)
            if kp.sources:
                formatted = " ・ ".join(_format_source(s) for s in kp.sources)
                lines.append(f"來源：{formatted}")

    lines.append("\n*值得關注*")
    lines.append(digest.watch_worthy)

    return {"text": "\n".join(lines)}


class SlackPublisher(Publisher):
    """Publishes a digest to a Slack channel via an incoming webhook."""

    def __init__(
        self,
        webhook_url: str,
        client: httpx.Client | None = None,
    ) -> None:
        self._webhook_url = webhook_url
        self._client = client or httpx.Client()

    def publish(self, digest: Digest) -> None:
        if not digest.overall_summary and not digest.key_points:
            return
        try:
            response = self._client.post(self._webhook_url, json=_build_payload(digest))
            response.raise_for_status()
        except Exception as exc:
            raise RuntimeError(f"Failed to publish to Slack: {exc}") from exc
