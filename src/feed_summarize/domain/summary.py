from dataclasses import dataclass


@dataclass(frozen=True)
class Summary:
    """Immutable output of the summarization step."""

    title: str
    summary: str
    url: str
