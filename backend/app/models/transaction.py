from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    user_id: Mapped[str] = mapped_column(String(64), index=True)
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(8))
    transaction_type: Mapped[str] = mapped_column(String(32), index=True)
    payment_method: Mapped[str] = mapped_column(String(32), index=True)
    merchant_category: Mapped[str] = mapped_column(String(64), index=True)
    city: Mapped[str] = mapped_column(String(64))
    country: Mapped[str] = mapped_column(String(64))
    device_id: Mapped[str] = mapped_column(String(64), index=True)
    device_type: Mapped[str] = mapped_column(String(32))
    ip_address: Mapped[str] = mapped_column(String(64))
    channel: Mapped[str] = mapped_column(String(32))
    status: Mapped[str] = mapped_column(String(32))
    failed_attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    old_balance_origin: Mapped[float] = mapped_column(Float)
    new_balance_origin: Mapped[float] = mapped_column(Float)
    old_balance_destination: Mapped[float] = mapped_column(Float)
    new_balance_destination: Mapped[float] = mapped_column(Float)
    time_since_last_txn_seconds: Mapped[int] = mapped_column(Integer)
    txn_count_1h: Mapped[int] = mapped_column(Integer)
    txn_count_24h: Mapped[int] = mapped_column(Integer)
    avg_amount_24h: Mapped[float] = mapped_column(Float)
    distance_from_last_location_km: Mapped[float] = mapped_column(Float)
    risk_score: Mapped[float] = mapped_column(Float, index=True)
    risk_level: Mapped[str] = mapped_column(String(16), index=True)
    decision_status: Mapped[str] = mapped_column(String(32), index=True)
    is_fraud: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    fraud_reason_tags: Mapped[list[str]] = mapped_column(JSONB)
    model_version: Mapped[str] = mapped_column(String(64))
    explanation: Mapped[list[str]] = mapped_column(JSONB)
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
