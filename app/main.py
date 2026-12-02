"""
Точка входа приложения.
Запускает FastAPI сервер с подключенными роутерами.
"""

import asyncio
from contextlib import asynccontextmanager
from loguru import logger

from fastapi import FastAPI

from app.api import services
from app.config import settings
from app.database import init_db, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Менеджер жизненного цикла приложения.
    Запускается при старте и остановке сервера.
    """
    # Старт: создаем таблицы и настраиваем логирование
    logger.info(f"Запуск {settings.APP_NAME}...")
    await init_db()

    # Настройка логирования
    logger.add(
        "provisioning.log",
        rotation="50 MB",
        retention="7 days",
        level=settings.LOG_LEVEL,
    )

    yield  # Приложение работает

    # Стоп: закрываем соединения
    logger.info("Остановка сервера...")
    await engine.dispose()


# Создаем FastAPI приложение
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Сервис автоматического подключения услуг телеком-операторов",
    lifespan=lifespan,
)

# Подключаем роутеры (API endpoints)
app.include_router(services.router)


@app.on_event("startup")
async def startup():
    """Дополнительная инициализация при старте."""
    logger.info("Приложение готово к работе!")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,  # Автоперезагрузка при изменениях в режиме DEBUG
    )
