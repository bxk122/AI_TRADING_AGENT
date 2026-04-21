from collections.abc import Callable, Sequence
from typing import Any

from langchain_core.tools import BaseTool
from langchain_xai import ChatXAI

from app.agents.providers.base import LLMProvider
from app.core.config import settings


class XAILLMProvider(LLMProvider):
    """LLM provider configured for xAI models using `XAI_API_KEY`."""

    def __init__(
        self,
        *,
        model: str | None = None,
        api_key: str | None = None,
        tools: Sequence[BaseTool | Callable[..., Any] | dict[str, Any]] | None = None,
        system_template_name: str = "default_trading_system",
        user_prompt_template: str | None = None,
        agent_name: str = "trading_specialist_agent",
        debug: bool = False,
        temperature: float | None = None,
        max_tokens: int | None = None,
        reasoning_effort: str | None = None,
    ) -> None:
        resolved_api_key = api_key
        if resolved_api_key is None and settings.xai_api_key is not None:
            resolved_api_key = settings.xai_api_key.get_secret_value()

        if not resolved_api_key:
            raise ValueError(
                "XAI_API_KEY is not configured. Set it in environment or .env before using XAILLMProvider."
            )

        chat_model = ChatXAI(
            model=model or settings.xai_model,
            api_key=resolved_api_key,
            temperature=temperature,
            max_tokens=max_tokens,
            reasoning_effort=reasoning_effort,
        )

        super().__init__(
            model=chat_model,
            tools=tools,
            system_template_name=system_template_name,
            user_prompt_template=user_prompt_template,
            agent_name=agent_name,
            debug=debug,
        )
