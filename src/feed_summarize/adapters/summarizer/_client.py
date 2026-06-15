from typing import Protocol

import httpx


class LLMClient(Protocol):
    """Protocol for a text completion client."""

    def complete(self, prompt: str) -> str: ...


class GeminiClient:
    """LLM client backed by the Gemini API (OpenAI-compatible endpoint)."""

    _BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-2.0-flash",
        client: httpx.Client | None = None,
    ) -> None:
        self._model = model
        self._client = client or httpx.Client(
            base_url=self._BASE_URL,
            headers={"Authorization": f"Bearer {api_key}"},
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
