from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

@lru_cache
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    GOOGLE_GENAI_USE_VERTEXAI: bool
    GOOGLE_API_KEY: str
    FMP_API_KEY: str
    FMP_BASE: str


settings = Settings()
