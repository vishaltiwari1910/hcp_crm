from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./hcp_crm.db"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_fallback_model: str = "llama-3.3-70b-versatile"
    api_prefix: str = "/api"

    @field_validator("database_url", mode="before")
    @classmethod
    def fallback_database_url(cls, value):
        return value or "sqlite:///./hcp_crm.db"


settings = Settings()
