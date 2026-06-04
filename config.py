from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration sourced from environment variables (or a local .env file)."""

    openai_api_key: str
    openai_model: str = "gpt-4o-mini"
    system_prompt: str = "You are a concise, helpful assistant. Keep answers short."

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
