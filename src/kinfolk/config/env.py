from pydantic_settings import BaseSettings, SettingsConfigDict


class Env(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="KINFOLK_", env_file=".env", extra="ignore"
    )

    data_dir: str = "data"
    profile_dir: str = "profile"
    user_agent: str = "kinfolk/0.1 (personal research tool; read-only)"
    picker_model: str = "anthropic/claude-haiku-5-5"
    researcher_model: str = "anthropic/claude-haiku-5-5"
    writer_model: str = "anthropic/claude-sonnet-5-5"
    checker_model: str = "anthropic/claude-sonnet-5-5"
    llm_api_key: str | None = None
    telegram_token: str | None = None
    telegram_chat_id: str | None = None

env = Env()