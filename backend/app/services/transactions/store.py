import uuid
from datetime import UTC, datetime
from copy import deepcopy

from sqlalchemy import func, select

from app.models.admin_review import AdminReview
from app.db.session import SessionLocal
from app.models.alert import Alert
from app.models.transaction import Transaction
from app.websocket.manager import dashboard_ws_manager


class TransactionStore:
    def has_data(self) -> bool:
        with SessionLocal() as session:
            return session.scalar(select(func.count()).select_from(Transaction)) > 0

    def insert(self, transaction: dict) -> None:
        with SessionLocal() as session:
            record = Transaction(**deepcopy(transaction))
            session.add(record)

            if transaction["decision_status"] == "held":
                session.add(
                    Alert(
                        id=f"alert_{transaction['id']}",
                        transaction_id=transaction["id"],
                        user_id=transaction["user_id"],
                        severity=transaction["risk_level"],
                        status="open",
                        title=f"Held transaction for {transaction['user_id']}",
                        created_at=record.created_at,
                        amount=transaction["amount"],
                        currency=transaction["currency"],
                        transaction_type=transaction["transaction_type"],
                        city=transaction["city"],
                        country=transaction["country"],
                        risk_score=transaction["risk_score"],
                    )
                )

            session.commit()
        dashboard_ws_manager.publish(
            {
                "type": "dashboard_snapshot",
                "data": self.get_live_snapshot(limit=50),
            }
        )

    def list_transactions(self, limit: int) -> list[dict]:
        with SessionLocal() as session:
            records = session.scalars(
                select(Transaction).order_by(Transaction.created_at.desc()).limit(limit)
            ).all()
            return [self._to_list_item(record) for record in records]

    def get_transaction(self, transaction_id: str) -> dict | None:
        with SessionLocal() as session:
            record = session.get(Transaction, transaction_id)
            if record is None:
                return None
            return self._to_detail(record)

    def list_alerts(self, limit: int) -> list[dict]:
        with SessionLocal() as session:
            records = session.scalars(select(Alert).order_by(Alert.created_at.desc()).limit(limit)).all()
            return [self._alert_to_dict(record) for record in records]

    def apply_review_action(self, transaction_id: str, action: str) -> dict | None:
        with SessionLocal() as session:
            record = session.get(Transaction, transaction_id)
            if record is None or record.decision_status != "held":
                return None

            if action == "approve":
                record.decision_status = "approved"
            elif action == "reject":
                record.decision_status = "rejected"
            else:
                record.decision_status = "marked_fraud"
                record.is_fraud = True

            alerts = session.scalars(select(Alert).where(Alert.transaction_id == transaction_id)).all()
            for alert in alerts:
                alert.status = "resolved"

            session.add(
                AdminReview(
                    id=f"review_{uuid.uuid4().hex}",
                    transaction_id=transaction_id,
                    action=action,
                    reviewed_by="system_admin_v1",
                    review_note=None,
                    reviewed_at=datetime.now(UTC),
                )
            )

            session.commit()
            session.refresh(record)
            dashboard_ws_manager.publish(
                {
                    "type": "dashboard_snapshot",
                    "data": self.get_live_snapshot(limit=50),
                }
            )
            return self._to_list_item(record)

    def list_review_history(self, transaction_id: str) -> list[dict]:
        with SessionLocal() as session:
            records = session.scalars(
                select(AdminReview)
                .where(AdminReview.transaction_id == transaction_id)
                .order_by(AdminReview.reviewed_at.desc())
            ).all()
            return [self._review_to_dict(record) for record in records]

    def get_summary(self) -> dict:
        with SessionLocal() as session:
            total_transactions = session.scalar(select(func.count()).select_from(Transaction)) or 0
            fraud_count = session.scalar(
                select(func.count()).select_from(Transaction).where(Transaction.is_fraud.is_(True))
            ) or 0
            held_count = session.scalar(
                select(func.count()).select_from(Transaction).where(Transaction.decision_status == "held")
            ) or 0
            marked_fraud_count = session.scalar(
                select(func.count()).select_from(Transaction).where(Transaction.decision_status == "marked_fraud")
            ) or 0
            approved_count = session.scalar(
                select(func.count()).select_from(Transaction).where(Transaction.decision_status == "approved")
            ) or 0
            rejected_count = session.scalar(
                select(func.count()).select_from(Transaction).where(Transaction.decision_status == "rejected")
            ) or 0

        return {
            "total_transactions": total_transactions,
            "fraud_count": fraud_count,
            "marked_fraud_count": marked_fraud_count,
            "held_count": held_count,
            "approved_count": approved_count,
            "rejected_count": rejected_count,
        }

    def get_live_snapshot(self, limit: int = 50) -> dict:
        return {
            "transactions": self.list_transactions(limit=limit),
            "alerts": self.list_alerts(limit=25),
            "summary": self.get_summary(),
        }

    def _to_list_item(self, record: Transaction) -> dict:
        return {
            "id": record.id,
            "created_at": record.created_at.isoformat(),
            "user_id": record.user_id,
            "amount": record.amount,
            "currency": record.currency,
            "transaction_type": record.transaction_type,
            "payment_method": record.payment_method,
            "merchant_category": record.merchant_category,
            "city": record.city,
            "country": record.country,
            "risk_score": record.risk_score,
            "risk_level": record.risk_level,
            "decision_status": record.decision_status,
            "is_fraud": record.is_fraud,
            "fraud_reason_tags": list(record.fraud_reason_tags or []),
        }

    def _to_detail(self, record: Transaction) -> dict:
        payload = self._to_list_item(record)
        payload.update(
            {
                "device_id": record.device_id,
                "device_type": record.device_type,
                "ip_address": record.ip_address,
                "channel": record.channel,
                "status": record.status,
                "failed_attempt_count": record.failed_attempt_count,
                "old_balance_origin": record.old_balance_origin,
                "new_balance_origin": record.new_balance_origin,
                "old_balance_destination": record.old_balance_destination,
                "new_balance_destination": record.new_balance_destination,
                "time_since_last_txn_seconds": record.time_since_last_txn_seconds,
                "txn_count_1h": record.txn_count_1h,
                "txn_count_24h": record.txn_count_24h,
                "avg_amount_24h": record.avg_amount_24h,
                "distance_from_last_location_km": record.distance_from_last_location_km,
                "model_version": record.model_version,
                "explanation": list(record.explanation or []),
            }
        )
        return payload

    def _alert_to_dict(self, record: Alert) -> dict:
        return {
            "id": record.id,
            "transaction_id": record.transaction_id,
            "user_id": record.user_id,
            "severity": record.severity,
            "status": record.status,
            "title": record.title,
            "created_at": record.created_at.isoformat(),
            "amount": record.amount,
            "currency": record.currency,
            "transaction_type": record.transaction_type,
            "city": record.city,
            "country": record.country,
            "risk_score": record.risk_score,
        }

    def _review_to_dict(self, record: AdminReview) -> dict:
        return {
            "id": record.id,
            "transaction_id": record.transaction_id,
            "action": record.action,
            "reviewed_by": record.reviewed_by,
            "review_note": record.review_note,
            "reviewed_at": record.reviewed_at.isoformat(),
        }


transaction_store = TransactionStore()
