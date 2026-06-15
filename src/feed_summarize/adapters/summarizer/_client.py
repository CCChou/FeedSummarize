from typing import Protocol

import httpx

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"


class LLMClient(Protocol):
    """Protocol for a text completion client."""

    def complete(self, prompt: str) -> str: ...


class OpenAICompatibleClient:
    """LLM client for any OpenAI-compatible API endpoint.

    Works with Groq, Gemini, Together AI, and any other provider that
    implements the OpenAI chat completions API. Pass GROQ_BASE_URL or
    GEMINI_BASE_URL as base_url, or supply your own.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str,
        client: httpx.Client | None = None,
    ) -> None:
        self._model = model
        self._client = client or httpx.Client(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=60.0,
        )

    def complete(self, prompt: str) -> str:
        try:
            response = self._client.post(
                "/chat/completions",
                json={
                    "model": self._model,
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except Exception as exc:
            raise RuntimeError(f"LLM request failed: {exc}") from exc
