from pydantic import BaseModel


class AlertItem(BaseModel):
    id: str
    transaction_id: str
    user_id: str
    severity: str
    status: str
    title: str
    created_at: str
    amount: float
    currency: str
    transaction_type: str
    city: str
    country: str
    risk_score: float


class AlertListResponse(BaseModel):
    items: list[AlertItem]
