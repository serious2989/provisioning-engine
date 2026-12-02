"""
Простые тесты для проверки API endpoints.
Запуск: pytest tests/ -v
"""

import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database import init_db, engine, async_session, Base


@pytest.fixture(scope="session")
async def client():
    """Создаем тестовый клиент."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture(scope="session", autouse=True)
async def setup_database():
    """Создаем тестовую БД перед тестами."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Очистка после тестов
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_health_check(client):
    """Проверка работоспособности API."""
    response = await client.get("/api/v1/services/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_connect_service_missing_data(client):
    """Проверка валидации: не хватает данных."""
    response = await client.post(
        "/api/v1/services/connect",
        json={
            # Не указали обязательные поля
        },
    )
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_connect_service_invalid_phone(client):
    """Проверка валидации: некорректный номер телефона."""
    response = await client.post(
        "/api/v1/services/connect",
        json={
            "client_id": 12345,
            "phone": "123",  # Слишком короткий
            "service_id": 1,
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_request_not_found(client):
    """Проверка: заявка не найдена."""
    response = await client.get("/api/v1/services/requests/999")
    assert response.status_code == 404
