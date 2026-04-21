from collections.abc import Callable, Sequence
from typing import Any

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import BaseTool
from pydantic import ValidationError

from app.agents.parsers.trading import TradingDecision
from app.agents.templates.prompt_manager import get_prompt


class LLMProvider:
    """LangChain agent provider with structured output enforcement."""

    DEFAULT_USER_PROMPT_TEMPLATE = (
        "Analyze {symbol} on {timeframe} timeframe.\n"
        "Additional context:\n{market_context}"
    )

    def __init__(
        self,
        model: str | BaseChatModel,
        *,
        tools: Sequence[BaseTool | Callable[..., Any] | dict[str, Any]] | None = None,
        system_template_name: str = "default_trading_system",
        user_prompt_template: str | None = None,
        agent_name: str = "trading_specialist_agent",
        debug: bool = False,
    ) -> None:
        self.model = model
        self.tools = tools or []
        self.system_template_name = system_template_name
        self.user_prompt_template = (
            user_prompt_template or self.DEFAULT_USER_PROMPT_TEMPLATE
        )
        self.agent_name = agent_name
        self.debug = debug

    def invoke(
        self,
        *,
        symbol: str,
        timeframe: str,
        market_context: str = "No additional market context provided.",
        tools: Sequence[BaseTool | Callable[..., Any] | dict[str, Any]] | None = None,
        **_: Any,
    ) -> TradingDecision:
        """Invoke LangChain agent and return a validated `TradingDecision`."""
        system_prompt = PromptTemplate.from_template(
            get_prompt(self.system_template_name)
        ).format(symbol=symbol, timeframe=timeframe)

        user_prompt = PromptTemplate.from_template(self.user_prompt_template).format(
            symbol=symbol,
            timeframe=timeframe,
            market_context=market_context,
        )

        agent = create_agent(
            model=self.model,
            tools=list(tools) if tools is not None else list(self.tools),
            system_prompt=system_prompt,
            response_format=ToolStrategy(TradingDecision, handle_errors=False),
            debug=self.debug,
            name=self.agent_name,
        )

        result = agent.invoke({"messages": [HumanMessage(content=user_prompt)]})
        structured_response = result.get("structured_response")
        if structured_response is None:
            raise ValueError(
                "Agent did not return a structured response. Ensure the model supports tool-based structured output."
            )
        if isinstance(structured_response, TradingDecision):
            return structured_response

        try:
            return TradingDecision.model_validate(structured_response)
        except ValidationError as exc:
            raise ValueError(
                "Agent returned malformed structured output that does not satisfy TradingDecision schema."
            ) from exc
