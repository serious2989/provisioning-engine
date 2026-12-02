"""
Конфигурация приложения.
Загружает переменные из .env файла.
Никогда не храните пароли/ключи прямо в коде!
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Настройки приложения из переменных окружения."""

    # Приложение
    APP_NAME: str = "Telecom Provisioning Engine"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # База данных
    DATABASE_URL: str = "sqlite+aiosqlite:///./provisioning.db"

    # API ключи
    API_KEY: str = "your_api_key_here"
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""

    # Настройки провайдера
    PROVIDER_API_URL: str = "https://provider.example.com/api/v1"
    PROVIDER_API_KEY: str = "provider_key_here"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Кэшированный доступ к настройкам."""
    return Settings()


settings = get_settings()
