import pytest
from pydantic import ValidationError

from app.agents.parsers.trading import TradingDecision


def test_trading_decision_accepts_hold_without_levels() -> None:
    decision = TradingDecision(
        action="hold",
        confidence=0.42,
        current_stock_price=183.15,
        rationale={
            "regime_summary": "Mixed regime with weak trend quality.",
            "setup_type": "failed setup / no-trade",
            "technical_evidence": ["Price trapped between major support and resistance."],
            "entry": None,
            "stop_loss": None,
            "targets": [],
            "risk_reward": None,
            "invalidation": "Break and close above resistance with strong volume.",
            "risk_notes": ["Upcoming CPI introduces event risk."],
        },
    )

    assert decision.action == "hold"
    assert decision.rationale.entry is None


def test_trading_decision_accepts_buy_with_required_levels() -> None:
    decision = TradingDecision(
        action="buy",
        confidence=0.73,
        current_stock_price=184.2,
        rationale={
            "regime_summary": "Uptrend with constructive pullback.",
            "setup_type": "trend pullback continuation",
            "technical_evidence": ["20 EMA held and RSI turned up from 45 zone."],
            "entry": "Buy above 184.20 on close.",
            "stop_loss": "178.90",
            "targets": ["189.50", "194.00"],
            "risk_reward": "1:2.2",
            "invalidation": "Daily close below 178.90.",
            "risk_notes": ["Earnings next week can increase gap risk."],
        },
    )

    assert decision.action == "buy"
    assert decision.rationale.targets


def test_trading_decision_rejects_buy_missing_levels() -> None:
    with pytest.raises(ValidationError):
        TradingDecision(
            action="buy",
            confidence=0.7,
            current_stock_price=185.0,
            rationale={
                "regime_summary": "Constructive trend.",
                "setup_type": "breakout continuation",
                "technical_evidence": ["Breakout above resistance on volume."],
                "entry": None,
                "stop_loss": None,
                "targets": [],
                "risk_reward": None,
                "invalidation": "Failed breakout back below prior resistance.",
                "risk_notes": [],
            },
        )
