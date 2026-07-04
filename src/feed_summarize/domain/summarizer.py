import json

from feed_summarize.domain.article import Article
from feed_summarize.domain.digest import Digest, KeyPoint
from feed_summarize.domain.interfaces import LLMClient

_CONTENT_LIMIT = 2000

_SYSTEM_PROMPT = (
    "你是一位專業的資訊彙整助理。"
    "你的任務是從一批 RSS 文章中，萃取出最重要的資訊，"
    "以清晰、客觀的繁體中文提供結構化的每日摘要。"
)

_PROMPT_TEMPLATE = """\
以下是從 Miniflux 取得的 RSS 文章資料（JSON 格式），\
每筆包含 title、url、content、published_at、feed 等欄位。\
請完成以下任務：

1. 整體摘要：用 2-3 句話概述這批文章的整體主題與趨勢。
2. 重點摘要：歸納出 3-5 個最重要的重點，每個重點包含：
   - 一句話標題
   - 2-3 句補充說明（包含關鍵數據、人物或事件）
   - 來源（格式：feed 名稱|文章標題|url）
3. 值得關注：指出跨文章的共同趨勢、矛盾觀點或值得後續追蹤的發展。

處理規則：
- content 欄位是 HTML，請忽略標籤、圖片與嵌入內容，只看文字
- 多篇文章講同一件事時合併成一個重點，並列出所有來源
- 按 published_at 判斷時效性，越新的消息優先
- 忽略廣告、公關稿或與主題無關的內容
- 使用繁體中文，語氣簡潔客觀

請以下列 JSON 格式回應，不要輸出其他文字：
{{
  "overall_summary": "2-3 句整體概述",
  "key_points": [
    {{
      "title": "一句話標題",
      "description": "2-3 句補充說明",
      "sources": ["feed 名稱|文章標題|url"]
    }}
  ],
  "watch_worthy": "值得關注的趨勢或發展"
}}

文章資料：
{entries_json}"""


def _build_prompt(articles: list[Article]) -> str:
    entries = [
        {
            "title": a.title,
            "url": a.url,
            "content": a.content[:_CONTENT_LIMIT],
            "published_at": a.published_at.isoformat(),
            "feed": a.source,
        }
        for a in articles
    ]
    return _PROMPT_TEMPLATE.format(
        entries_json=json.dumps(entries, ensure_ascii=False, indent=2)
    )


def _strip_markdown(response: str) -> str:
    """Strip markdown code fences that some LLMs wrap around JSON output."""
    stripped = response.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        # drop first line (```json or ```) and last line (```)
        stripped = "\n".join(lines[1:-1]).strip()
    return stripped


def _parse_response(response: str) -> Digest:
    cleaned = _strip_markdown(response)
    try:
        data = json.loads(cleaned)
        key_points = tuple(
            KeyPoint(
                title=kp["title"],
                description=kp["description"],
                sources=tuple(kp["sources"]),
            )
            for kp in data["key_points"]
        )
        return Digest(
            overall_summary=data["overall_summary"],
            key_points=key_points,
            watch_worthy=data["watch_worthy"],
        )
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise RuntimeError(
            f"Failed to parse LLM response: {exc}\nRaw response: {response!r}"
        ) from exc


_EMPTY_DIGEST = Digest(overall_summary="", key_points=(), watch_worthy="")


class Summarizer:
    """Domain service that produces a structured daily digest from a batch
    of articles. Owns the prompt, selection rules, and response parsing.
    Calls LLMClient for the actual API transport."""

    def __init__(self, client: LLMClient) -> None:
        self._client = client

    def summarize(self, articles: list[Article]) -> Digest:
        if not articles:
            return _EMPTY_DIGEST
        response = self._client.complete(
            _build_prompt(articles),
            system=_SYSTEM_PROMPT,
        )
        return _parse_response(response)
