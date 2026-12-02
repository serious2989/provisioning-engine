"""
Бизнес-логика проVISIONING (подключения услуг).
Здесь происходит основная работа: проверка данных, вызов API, запись результата.
"""

from datetime import datetime
from typing import Optional
from loguru import logger

import httpx

from app.config import settings
from app.models import ClientRequest, Service


class ProvisioningError(Exception):
    """Исключение при ошибках проVISIONING."""
    pass


class ProviderAPIError(ProvisioningError):
    """Ошибка при обращении к API провайдера."""
    pass


class Provisioner:
    """
    Движок подключения услуг.
    Отвечает за:
    1. Валидацию входных данных
    2. Вызов API провайдера
    3. Сохранение результата в БД
    4. Генерацию уведомлений
    """

    def __init__(self):
        self.provider_api_url = settings.PROVIDER_API_URL
        self.provider_api_key = settings.PROVIDER_API_KEY
        self.client = httpx.AsyncClient(
            base_url=self.provider_api_url,
            headers={"Authorization": f"Bearer {self.provider_api_key}"},
            timeout=30.0,  # Таймаут 30 секунд
        )

    async def validate_request(self, client_id: int, phone: str, service_id: int) -> bool:
        """
        Проверка входных данных.
        Возвращает True, если всё ок, иначе бросает исключение.
        """
        if not phone or len(phone) < 10:
            raise ProvisioningError("Некорректный номер телефона")

        if client_id <= 0:
            raise ProvisioningError("Некорректный ID клиента")

        if service_id <= 0:
            raise ProvisioningError("Некорректный ID услуги")

        logger.info(f"Валидация прошла: client={client_id}, phone={phone}, service={service_id}")
        return True

    async def call_provider_api(self, phone: str, service_id: int) -> dict:
        """
        Вызов API провайдера для подключения услуги.
        Возвращает ответ от провайдера.
        """
        try:
            response = await self.client.post(
                "/connect",
                json={
                    "phone": phone,
                    "service_id": service_id,
                },
            )

            if response.status_code != 200:
                raise ProviderAPIError(
                    f"Провайдер вернул ошибку {response.status_code}: {response.text}"
                )

            data = response.json()
            logger.info(f"Ответ от провайдера: {data}")
            return data

        except httpx.TimeoutException:
            raise ProviderAPIError("Провайдер не ответил в срок (таймаут)")
        except httpx.HTTPError as e:
            raise ProviderAPIError(f"Ошибка HTTP при обращении к провайдеру: {e}")

    async def process_request(
        self, client_id: int, phone: str, service_id: int
    ) -> dict:
        """
        Полный цикл обработки заявки:
        1. Валидация
        2. Вызов API
        3. Сохранение результата
        """
        logger.info(f"Начало обработки заявки: client={client_id}, phone={phone}")

        # Шаг 1: Валидация
        await self.validate_request(client_id, phone, service_id)

        # Шаг 2: Вызов API провайдера
        try:
            provider_result = await self.call_provider_api(phone, service_id)

            # Шаг 3: Успех
            logger.info(f"Успешное подключение: {provider_result}")
            return {
                "status": "success",
                "provider_response": provider_result,
                "message": "Услуга подключена успешно",
            }

        except ProviderAPIError as e:
            # Шаг 4: Ошибка
            logger.error(f"Ошибка подключения: {e}")
            return {
                "status": "failed",
                "error_message": str(e),
                "message": "Не удалось подключить услугу",
            }

    async def close(self):
        """Закрыть HTTP-клиент."""
        await self.client.aclose()


# Глобальный экземпляр (для использования в FastAPI)
provisioner = Provisioner()
