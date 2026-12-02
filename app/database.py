"""
Подключение к базе данных.
Поддерживает SQLite (локально) и PostgreSQL (продакшен).
"""

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlmodel import SQLModel

from app.config import settings


class Base(SQLModel):
    """Базовый класс для ORM-моделей."""
    __abstract__ = True


# Создаем движок для асинхронной работы с БД
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # Логируем SQL-запросы в режиме DEBUG
    future=True,
)

# Сессии для работы с БД
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncSession:
    """
    Генератор для получения сессии БД.
    Используется в FastAPI для автоматического закрытия соединения.
    """
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Создать все таблицы. Импортируем модели чтобы они зарегистрировались."""
    # Импортируем модели — они автоматически регистрируются в Base.metadata через SQLModel
    # noqa: F401
    from app.models import ClientRequest, Service, TelegramNotification  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
