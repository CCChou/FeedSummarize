import pytest

from feed_summarize.main import main


class TestMain:
    def test_raises_when_miniflux_url_missing(self, monkeypatch):
        monkeypatch.delenv("MINIFLUX_BASE_URL", raising=False)

        with pytest.raises(RuntimeError, match="MINIFLUX_BASE_URL"):
            main()

    def test_raises_when_miniflux_api_key_missing(self, monkeypatch):
        monkeypatch.setenv("MINIFLUX_BASE_URL", "http://localhost:8080")
        monkeypatch.delenv("MINIFLUX_API_KEY", raising=False)

        with pytest.raises(RuntimeError, match="MINIFLUX_API_KEY"):
            main()

    def test_raises_when_gemini_api_key_missing(self, monkeypatch):
        monkeypatch.setenv("MINIFLUX_BASE_URL", "http://localhost:8080")
        monkeypatch.setenv("MINIFLUX_API_KEY", "key")
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)

        with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
            main()

    def test_raises_when_slack_webhook_missing(self, monkeypatch):
        monkeypatch.setenv("MINIFLUX_BASE_URL", "http://localhost:8080")
        monkeypatch.setenv("MINIFLUX_API_KEY", "key")
        monkeypatch.setenv("GEMINI_API_KEY", "key")
        monkeypatch.delenv("SLACK_WEBHOOK_URL", raising=False)

        with pytest.raises(RuntimeError, match="SLACK_WEBHOOK_URL"):
            main()
