"""Application configuration using Pydantic BaseSettings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for application settings and environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    TIKTOKEN_ENCODING: str = "cl100k_base"
    MODEL_NAME: str = "gpt-4o"
    INPUT_COST_PER_1M_TOKENS: float = 2.50
    OUTPUT_COST_PER_1M_TOKENS: float = 10.00

    ENABLE_FAULT_SIMULATION: bool = False
    FAULT_RATE: float = 0.05
    MAX_RETRIES: int = 3
    BASE_RETRY_DELAY_SECONDS: float = 0.5
    MAX_RETRY_DELAY_SECONDS: float = 5.0
    STAGE_TIMEOUT_SECONDS: float = 10.0

    OPENAI_API_KEY: str = ""


settings = Settings()
