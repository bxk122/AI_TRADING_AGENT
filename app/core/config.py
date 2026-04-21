from functools import lru_cache

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Trading Agent API"
    app_version: str = "0.1.0"
    environment: str = "local"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    allowed_origins: list[str] = ["*"]
    xai_api_key: SecretStr | None = Field(
        default=None,
        validation_alias=AliasChoices("APP_XAI_API_KEY", "XAI_API_KEY"),
    )
    xai_model: str = Field(
        default="grok-4-fast-reasoning",
        validation_alias=AliasChoices("APP_XAI_MODEL", "XAI_MODEL"),
    )
    alphavantage_api_key: SecretStr | None = Field(
        default=None,
        validation_alias=AliasChoices("APP_ALPHAVANTAGE_API_KEY", "ALPHAVANTAGE_API_KEY"),
    )
    alphavantage_base_url: str = Field(
        default="https://www.alphavantage.co/query",
        validation_alias=AliasChoices("APP_ALPHAVANTAGE_BASE_URL", "ALPHAVANTAGE_BASE_URL"),
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="APP_",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
