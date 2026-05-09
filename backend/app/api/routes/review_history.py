from fastapi import APIRouter

from app.schemas.review_history import ReviewHistoryResponse
from app.services.transactions.store import transaction_store

router = APIRouter()


@router.get("/transaction/{transaction_id}", response_model=ReviewHistoryResponse)
def get_transaction_review_history(transaction_id: str) -> ReviewHistoryResponse:
    return ReviewHistoryResponse(items=transaction_store.list_review_history(transaction_id))
