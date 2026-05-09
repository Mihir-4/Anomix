from pydantic import BaseModel


class TransactionSummary(BaseModel):
    total_transactions: int
    fraud_count: int
    marked_fraud_count: int
    held_count: int
    approved_count: int
    rejected_count: int


class TransactionListItem(BaseModel):
    id: str
    created_at: str
    user_id: str
    amount: float
    currency: str
    transaction_type: str
    payment_method: str
    merchant_category: str
    city: str
    country: str
    risk_score: float
    risk_level: str
    decision_status: str
    is_fraud: bool
    fraud_reason_tags: list[str]


class TransactionDetail(TransactionListItem):
    device_id: str
    device_type: str
    ip_address: str
    channel: str
    status: str
    failed_attempt_count: int
    old_balance_origin: float
    new_balance_origin: float
    old_balance_destination: float
    new_balance_destination: float
    time_since_last_txn_seconds: int
    txn_count_1h: int
    txn_count_24h: int
    avg_amount_24h: float
    distance_from_last_location_km: float
    model_version: str
    explanation: list[str]


class TransactionListResponse(BaseModel):
    items: list[TransactionListItem]
    summary: TransactionSummary
