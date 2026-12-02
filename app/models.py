"""
ORM-модели (таблицы базы данных).
Описывают структуру данных: заявки, услуги, провайдеры.
"""

from datetime import datetime, timezone, timedelta
from sqlmodel import SQLModel, Field


# Хелпер для UTC timestamp в SQLite (SQLite хранит как строки)
class _UTCNow:
    """wrapper для datetime.now(timezone.utc) совместимый с default/onupdate."""
    def __call__(self):
        return datetime.now(timezone.utc)


utc = _UTCNow()


class Service(SQLModel, table=True):
    """Таблица услуг, которые можно подключить."""

    __tablename__ = "services"

    id: int = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    provider_id: int = Field(index=True)
    description: str = ""
    is_active: bool = Field(default=True)


class ClientRequest(SQLModel, table=True):
    """Таблица заявок на подключение услуги."""

    __tablename__ = "client_requests"

    id: int = Field(default=None, primary_key=True)
    client_id: int = Field(index=True)
    phone: str = Field(index=True)
    service_id: int = Field(index=True)
    status: str = Field(default="pending", index=True)
    provider_response: str = ""
    error_message: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_completed: bool = Field(default=False)


class TelegramNotification(SQLModel, table=True):
    """Таблица уведомлений в Telegram."""

    __tablename__ = "telegram_notifications"

    id: int = Field(default=None, primary_key=True)
    request_id: int = Field(index=True)
    message: str
    is_sent: bool = Field(default=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
