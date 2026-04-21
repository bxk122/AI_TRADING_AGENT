from collections.abc import Callable
from typing import Any

from app.agents.trading_graph.graph import compile_trading_graph

GraphFactory = Callable[[], Any]

_GRAPH_REGISTRY: dict[str, GraphFactory] = {
    "trading_v1": compile_trading_graph,
}


def available_graphs() -> tuple[str, ...]:
    return tuple(sorted(_GRAPH_REGISTRY.keys()))


def get_graph(name: str = "trading_v1") -> Any:
    try:
        graph_factory = _GRAPH_REGISTRY[name]
    except KeyError as exc:
        raise ValueError(
            f"Unknown graph '{name}'. Available graphs: {', '.join(available_graphs())}"
        ) from exc
    return graph_factory()


def register_graph(
    name: str, graph_factory: GraphFactory, *, overwrite: bool = False
) -> None:
    if not overwrite and name in _GRAPH_REGISTRY:
        raise ValueError(f"Graph '{name}' is already registered.")
    _GRAPH_REGISTRY[name] = graph_factory
