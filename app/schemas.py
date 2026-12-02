"""
Pydantic-схемы для валидации данных.
Описывают формат JSON, который принимает/возвращает API.
"""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


# --- Входящие данные (запросы) ---

class ServiceRequest(BaseModel):
    """Запрос на подключение услуги."""

    client_id: int = Field(..., description="ID клиента")
    phone: str = Field(..., description="Телефон абонента", min_length=10, max_length=15)
    service_id: int = Field(..., description="ID услуги")
    extra_data: Optional[dict] = Field(default=None, description="Дополнительные данные")


class BatchRequest(BaseModel):
    """Массовая заявка (несколько услуг сразу)."""

    client_id: int = Field(..., description="ID клиента")
    services: list[dict] = Field(..., description="Список услуг для подключения")


# --- Исходящие данные (ответы) ---

class ServiceResponse(BaseModel):
    """Ответ об услуге."""

    id: int
    name: str
    provider_id: int
    is_active: bool

    class Config:
        from_attributes = True


class RequestResponse(BaseModel):
    """Ответ о статусе заявки."""

    id: int
    client_id: int
    phone: str
    service_id: int
    status: str
    provider_response: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class NotificationResponse(BaseModel):
    """Ответ о уведомлении."""

    id: int
    request_id: int
    message: str
    is_sent: bool
    created_at: datetime

    class Config:
        from_attributes = True


# --- Статусы ---

class StatusUpdate(BaseModel):
    """Обновление статуса заявки."""

    request_id: int
    status: str  # pending, processing, success, failed
    message: Optional[str] = None
