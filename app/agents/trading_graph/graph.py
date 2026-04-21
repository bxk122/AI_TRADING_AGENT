from langgraph.graph import END, START, StateGraph

from app.agents.trading_graph.nodes.analyze import analyze_market
from app.agents.trading_graph.state import TradingGraphState


def compile_trading_graph():
    builder = StateGraph(TradingGraphState)
    builder.add_node("analyze_market", analyze_market)
    builder.add_edge(START, "analyze_market")
    builder.add_edge("analyze_market", END)
    return builder.compile()
