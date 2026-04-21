from app.agents.registry import available_graphs, get_graph


def test_registry_exposes_trading_graph() -> None:
    assert "trading_v1" in available_graphs()


def test_registered_graph_runs() -> None:
    graph = get_graph("trading_v1")

    result = graph.invoke({"messages": [], "symbol": "AAPL", "timeframe": "1h"})

    assert result["analysis"] == "Baseline analysis for AAPL on 1h."
    assert result["messages"]
