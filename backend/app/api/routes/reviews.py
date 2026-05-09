from fastapi import APIRouter, HTTPException

from app.schemas.review import ReviewActionRequest, ReviewActionResponse
from app.services.transactions.store import transaction_store

router = APIRouter()


@router.post("/{transaction_id}", response_model=ReviewActionResponse)
def review_transaction(transaction_id: str, request: ReviewActionRequest) -> ReviewActionResponse:
    updated = transaction_store.apply_review_action(transaction_id, request.action)
    if updated is None:
        raise HTTPException(status_code=404, detail="Held transaction not found")
    return ReviewActionResponse(transaction=updated)
