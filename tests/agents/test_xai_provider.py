import pytest
from pydantic import SecretStr

from app.agents.providers.xai import XAILLMProvider


def test_xai_provider_uses_settings_key_and_model(monkeypatch) -> None:
    captured: dict = {}

    class _FakeChatXAI:
        def __init__(self, **kwargs):
            captured["kwargs"] = kwargs

    class _DummySettings:
        xai_api_key = SecretStr("settings-key")
        xai_model = "grok-test-model"

    monkeypatch.setattr("app.agents.providers.xai.ChatXAI", _FakeChatXAI)
    monkeypatch.setattr("app.agents.providers.xai.settings", _DummySettings())

    provider = XAILLMProvider()

    assert captured["kwargs"]["api_key"] == "settings-key"
    assert captured["kwargs"]["model"] == "grok-test-model"
    assert provider.model.__class__.__name__ == "_FakeChatXAI"


def test_xai_provider_raises_without_key(monkeypatch) -> None:
    class _DummySettings:
        xai_api_key = None
        xai_model = "grok-test-model"

    monkeypatch.setattr("app.agents.providers.xai.settings", _DummySettings())

    with pytest.raises(ValueError, match="XAI_API_KEY"):
        XAILLMProvider()
