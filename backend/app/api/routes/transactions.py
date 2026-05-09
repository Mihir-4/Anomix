from fastapi import APIRouter, HTTPException

from app.schemas.transaction import TransactionDetail, TransactionListResponse
from app.services.transactions.store import transaction_store

router = APIRouter()


@router.get("", response_model=TransactionListResponse)
def list_transactions(limit: int = 50) -> TransactionListResponse:
    return TransactionListResponse(
        items=transaction_store.list_transactions(limit=limit),
        summary=transaction_store.get_summary(),
    )


@router.get("/{transaction_id}", response_model=TransactionDetail)
def get_transaction(transaction_id: str) -> TransactionDetail:
    transaction = transaction_store.get_transaction(transaction_id)
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return TransactionDetail(**transaction)
