from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    # Telegram
    telegram_bot_token: str = ""

    # Database
    database_url: str = "sqlite+aiosqlite:///./orchbot.db"

    # Chains (RPC URLs)
    ethereum_rpc_url: str = ""
    arbitrum_rpc_url: str = ""
    polygon_rpc_url: str = ""
    optimism_rpc_url: str = ""
    base_rpc_url: str = ""

    # Optional: Alchemy/Infura alternatives
    alchemy_api_key: str = ""
    infura_project_id: str = ""

    # Trading
    default_gas_limit: int = 210000
    gas_price_multiplier: float = 1.1

    # DCA
    dca_check_interval_seconds: int = 60

    # Logging
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
