import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.agents.providers import XAILLMProvider


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Manual smoke test for XAILLMProvider."
    )
    parser.add_argument("--symbol", default="AAPL", help="Ticker symbol to analyze.")
    parser.add_argument(
        "--timeframe", default="1d", help="Timeframe for analysis, e.g. 1h, 4h, 1d."
    )
    parser.add_argument(
        "--context",
        default="Price recently pulled back toward the 20 EMA with mixed momentum.",
        help="Optional market context passed to the agent.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    provider = XAILLMProvider()
    result = provider.invoke(
        symbol=args.symbol,
        timeframe=args.timeframe,
        market_context=args.context,
    )
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
