from dataclasses import dataclass


@dataclass(frozen=True)
class KeyPoint:
    """One important topic distilled from one or more articles."""

    title: str
    description: str
    sources: tuple[str, ...]  # each entry: "feed名稱|文章標題|url"


@dataclass(frozen=True)
class Digest:
    """Immutable output of the summarization step — a full daily digest."""

    overall_summary: str
    key_points: tuple[KeyPoint, ...]
    watch_worthy: str
