from pydantic_settings import BaseSettings, SettingsConfigDict


class Env(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="KINFOLK_", env_file=".env", extra="ignore"
    )

    data_dir: str = "data"
    user_agent: str = "kinfolk/0.1 (personal research tool; read-only)"

env = Env()