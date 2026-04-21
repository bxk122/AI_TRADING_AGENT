from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Rationale(BaseModel):
    """Structured technical rationale backing the trading decision."""

    model_config = ConfigDict(strict=True, extra="forbid")

    regime_summary: str = Field(
        description="High-level market regime summary for the symbol (trend/range/transition)."
    )
    setup_type: str = Field(
        description="Setup classification such as trend pullback, breakout continuation, range mean reversion, or no-trade."
    )
    technical_evidence: list[str] = Field(
        min_length=1,
        description="Key technical signals supporting the decision (trend, momentum, volatility, volume, structure).",
    )
    entry: str | None = Field(
        default=None,
        description="Entry trigger/zone for buy or sell decisions. Use null for hold decisions.",
    )
    stop_loss: str | None = Field(
        default=None,
        description="Stop-loss or invalidation level for buy or sell decisions. Use null for hold decisions.",
    )
    targets: list[str] = Field(
        default_factory=list,
        description="Profit target levels or zones. Empty for hold decisions.",
    )
    risk_reward: str | None = Field(
        default=None,
        description="Risk-reward estimate (for example '1:2.4'). Use null for hold decisions.",
    )
    invalidation: str = Field(
        description="Condition that invalidates the current thesis."
    )
    risk_notes: list[str] = Field(
        default_factory=list,
        description="Important risk notes (event risk, liquidity, gap risk, correlation risk).",
    )


class TradingDecision(BaseModel):
    """Structured trading decision returned by the agent."""

    model_config = ConfigDict(strict=True, extra="forbid")

    action: Literal["buy", "sell", "hold"] = Field(
        description="Recommended action for the symbol."
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Model confidence score in the recommended action, from 0 to 1.",
    )
    current_stock_price: float | None = Field(
        ...,
        ge=0.0,
        description="Current stock price used for the decision. Use null when real-time price is unavailable.",
    )
    rationale: Rationale = Field(
        description="Structured technical rationale supporting the recommendation."
    )

    @model_validator(mode="after")
    def validate_levels_for_active_trade(self) -> "TradingDecision":
        if self.action == "hold":
            return self

        if (
            self.current_stock_price is None
            or
            self.rationale.entry is None
            or self.rationale.stop_loss is None
            or not self.rationale.targets
            or self.rationale.risk_reward is None
        ):
            raise ValueError(
                "buy/sell decisions must include current_stock_price, rationale.entry, rationale.stop_loss, at least one rationale.target, and rationale.risk_reward."
            )
        return self
