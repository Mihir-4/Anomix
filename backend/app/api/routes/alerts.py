from fastapi import APIRouter

from app.schemas.alert import AlertListResponse
from app.services.transactions.store import transaction_store

router = APIRouter()


@router.get("", response_model=AlertListResponse)
def list_alerts(limit: int = 25) -> AlertListResponse:
    return AlertListResponse(items=transaction_store.list_alerts(limit=limit))
