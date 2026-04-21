from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    apca_api_key_id: str = Field(..., alias="APCA_API_KEY_ID")
    apca_api_secret_key: str = Field(..., alias="APCA_API_SECRET_KEY")
    alpaca_env: Literal["paper", "live"] = Field("paper", alias="ALPACA_ENV")
    log_level: str = Field("INFO", alias="LOG_LEVEL")

    @property
    def is_paper(self) -> bool:
        return self.alpaca_env == "paper"


@lru_cache
def get_settings() -> Settings:
    return Settings()
