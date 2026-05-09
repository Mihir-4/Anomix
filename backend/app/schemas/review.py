from typing import Literal

from pydantic import BaseModel

from app.schemas.transaction import TransactionListItem

ReviewAction = Literal["approve", "reject", "mark_fraud"]


class ReviewActionRequest(BaseModel):
    action: ReviewAction


class ReviewActionResponse(BaseModel):
    transaction: TransactionListItem
