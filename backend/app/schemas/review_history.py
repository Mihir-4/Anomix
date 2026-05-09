from pydantic import BaseModel


class ReviewHistoryItem(BaseModel):
    id: str
    transaction_id: str
    action: str
    reviewed_by: str
    review_note: str | None
    reviewed_at: str


class ReviewHistoryResponse(BaseModel):
    items: list[ReviewHistoryItem]
