from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.database import get_db
from app.models import ClientRequest, Service
from app.schemas import ServiceRequest, RequestResponse, StatusUpdate
from app.services.provisioner import provisioner, ProvisioningError

router = APIRouter(prefix="/api/v1/services", tags=["services"])


@router.post("/connect", response_model=RequestResponse)
async def connect_service(
    request: ServiceRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Подключить услугу абоненту.

    - **client_id**: ID клиента
    - **phone**: Телефон абонента
    - **service_id**: ID услуги

    Возвращает статус обработки заявки.
    """
    try:
        # Создаем заявку в БД
        db_request = ClientRequest(
            client_id=request.client_id,
            phone=request.phone,
            service_id=request.service_id,
            status="processing",
        )
        db.add(db_request)
        await db.commit()
        await db.refresh(db_request)

        # Обрабатываем через провайдер
        result = await provisioner.process_request(
            request.client_id, request.phone, request.service_id
        )

        # Обновляем статус в БД
        db_request.status = result["status"]
        if result["status"] == "success":
            db_request.provider_response = str(result.get("provider_response"))
        else:
            db_request.error_message = result.get("error_message", "")

        await db.commit()
        await db.refresh(db_request)

        return RequestResponse.model_validate(db_request)

    except ProvisioningError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/requests/{request_id}", response_model=RequestResponse)
async def get_request_status(
    request_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Получить статус заявки по ID."""
    request_obj = await db.get(ClientRequest, request_id)
    if not request_obj:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return RequestResponse.model_validate(request_obj)


@router.get("/requests", response_model=list[RequestResponse])
async def list_requests(
    client_id: Optional[int] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Список заявок с фильтрами."""
    stmt = select(ClientRequest)

    if client_id is not None:
        stmt = stmt.where(ClientRequest.client_id == client_id)
    if status:
        stmt = stmt.where(ClientRequest.status == status)

    result = await db.execute(stmt)
    requests = result.scalars().all()
    return [RequestResponse.model_validate(r) for r in requests]


@router.patch("/requests/{request_id}/status", response_model=RequestResponse)
async def update_request_status(
    request_id: int,
    update: StatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Ручное обновление статуса заявки (для администраторов)."""
    request_obj = await db.get(ClientRequest, request_id)
    if not request_obj:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    request_obj.status = update.status
    if update.message:
        request_obj.error_message = update.message
    await db.commit()
    await db.refresh(request_obj)

    return RequestResponse.model_validate(request_obj)


@router.get("/health")
async def health_check():
    """Проверка работоспособности API."""
    return {"status": "healthy", "service": "Provisioning Engine"}
