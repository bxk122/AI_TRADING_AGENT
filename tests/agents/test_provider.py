import pytest
from langchain.agents.structured_output import ToolStrategy

from app.agents.providers.base import LLMProvider


def _valid_structured_response() -> dict:
    return {
        "action": "hold",
        "confidence": 0.55,
        "current_stock_price": 183.15,
        "rationale": {
            "regime_summary": "Mixed trend quality.",
            "setup_type": "failed setup / no-trade",
            "technical_evidence": ["Price is inside a noisy range with weak volume."],
            "entry": None,
            "stop_loss": None,
            "targets": [],
            "risk_reward": None,
            "invalidation": "Confirmed close above range resistance with volume.",
            "risk_notes": ["CPI release can increase volatility."],
        },
    }


def test_provider_invokes_agent_with_templates(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict = {}

    class _FakeAgent:
        def invoke(self, payload: dict) -> dict:
            captured["payload"] = payload
            return {"structured_response": _valid_structured_response()}

    def _fake_create_agent(**kwargs):
        captured["create_agent_kwargs"] = kwargs
        return _FakeAgent()

    monkeypatch.setattr(
        "app.agents.providers.base.create_agent",
        _fake_create_agent,
    )

    provider = LLMProvider(model="xai:grok-4-fast-reasoning")
    decision = provider.invoke(
        symbol="AAPL",
        timeframe="1d",
        market_context="Trend pullback near daily support.",
    )

    assert decision.action == "hold"
    assert "AAPL" in captured["create_agent_kwargs"]["system_prompt"]
    assert "1d" in captured["create_agent_kwargs"]["system_prompt"]
    response_format = captured["create_agent_kwargs"]["response_format"]
    assert isinstance(response_format, ToolStrategy)
    assert response_format.handle_errors is False
    assert (
        captured["payload"]["messages"][0].content
        == "Analyze AAPL on 1d timeframe.\nAdditional context:\nTrend pullback near daily support."
    )


def test_provider_raises_when_structured_output_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _FakeAgent:
        def invoke(self, payload: dict) -> dict:
            return {"messages": payload["messages"]}

    monkeypatch.setattr(
        "app.agents.providers.base.create_agent",
        lambda **kwargs: _FakeAgent(),
    )

    provider = LLMProvider(model="xai:grok-4-fast-reasoning")

    with pytest.raises(ValueError, match="structured response"):
        provider.invoke(symbol="AAPL", timeframe="1d")


def test_provider_raises_when_structured_output_is_malformed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _FakeAgent:
        def invoke(self, payload: dict) -> dict:
            return {"structured_response": {"action": "buy"}}

    monkeypatch.setattr(
        "app.agents.providers.base.create_agent",
        lambda **kwargs: _FakeAgent(),
    )

    provider = LLMProvider(model="xai:grok-4-fast-reasoning")

    with pytest.raises(ValueError, match="malformed structured output"):
        provider.invoke(symbol="AAPL", timeframe="1d")
