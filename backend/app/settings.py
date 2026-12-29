from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 60

    telegram_bot_token: str
    telegram_bot_username: str
    telegram_webhook_secret: str
    telegram_mini_app_short_name: str = ""

    supabase_url: str
    supabase_service_role_key: str
    supabase_documents_bucket: str = "documents"
    supabase_products_bucket: str = "products"

    cors_allow_origins: list[str] = ["*"]

    @property
    def sqlalchemy_database_url(self) -> str:
        """Force the psycopg2 driver: a plain postgresql:// URL can otherwise
        resolve to a different driver depending on what's importable, which
        is not necessarily what requirements.txt installs."""
        if self.database_url.startswith("postgresql://"):
            return self.database_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        return self.database_url


settings = Settings()
