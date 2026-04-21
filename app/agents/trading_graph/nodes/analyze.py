from langchain_core.messages import AIMessage

from app.agents.templates.prompt_manager import render_prompt
from app.agents.trading_graph.state import TradingGraphState


def analyze_market(state: TradingGraphState) -> TradingGraphState:
    symbol = state.get("symbol", "SPY")
    timeframe = state.get("timeframe", "1d")
    prompt = render_prompt("default_trading_system", symbol=symbol, timeframe=timeframe)

    analysis = f"Baseline analysis for {symbol} on {timeframe}."
    message = AIMessage(content=f"{analysis}\nPrompt:\n{prompt}")

    return {
        "analysis": analysis,
        "messages": [message],
    }
