"""initial schema

Revision ID: 20260508_0001
Revises: None
Create Date: 2026-05-08 00:00:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20260508_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "admin_reviews",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("transaction_id", sa.String(length=36), nullable=False),
        sa.Column("action", sa.String(length=32), nullable=False),
        sa.Column("reviewed_by", sa.String(length=64), nullable=False),
        sa.Column("review_note", sa.Text(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_admin_reviews_action"), "admin_reviews", ["action"], unique=False)
    op.create_index(op.f("ix_admin_reviews_reviewed_at"), "admin_reviews", ["reviewed_at"], unique=False)
    op.create_index(op.f("ix_admin_reviews_transaction_id"), "admin_reviews", ["transaction_id"], unique=False)

    op.create_table(
        "alerts",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("transaction_id", sa.String(length=36), nullable=False),
        sa.Column("severity", sa.String(length=16), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_alerts_created_at"), "alerts", ["created_at"], unique=False)
    op.create_index(op.f("ix_alerts_severity"), "alerts", ["severity"], unique=False)
    op.create_index(op.f("ix_alerts_status"), "alerts", ["status"], unique=False)
    op.create_index(op.f("ix_alerts_transaction_id"), "alerts", ["transaction_id"], unique=False)

    op.create_table(
        "transactions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("user_id", sa.String(length=64), nullable=False),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("transaction_type", sa.String(length=32), nullable=False),
        sa.Column("payment_method", sa.String(length=32), nullable=False),
        sa.Column("merchant_category", sa.String(length=64), nullable=False),
        sa.Column("city", sa.String(length=64), nullable=False),
        sa.Column("country", sa.String(length=64), nullable=False),
        sa.Column("device_id", sa.String(length=64), nullable=False),
        sa.Column("device_type", sa.String(length=32), nullable=False),
        sa.Column("ip_address", sa.String(length=64), nullable=False),
        sa.Column("channel", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("failed_attempt_count", sa.Integer(), nullable=False),
        sa.Column("old_balance_origin", sa.Float(), nullable=False),
        sa.Column("new_balance_origin", sa.Float(), nullable=False),
        sa.Column("old_balance_destination", sa.Float(), nullable=False),
        sa.Column("new_balance_destination", sa.Float(), nullable=False),
        sa.Column("time_since_last_txn_seconds", sa.Integer(), nullable=False),
        sa.Column("txn_count_1h", sa.Integer(), nullable=False),
        sa.Column("txn_count_24h", sa.Integer(), nullable=False),
        sa.Column("avg_amount_24h", sa.Float(), nullable=False),
        sa.Column("distance_from_last_location_km", sa.Float(), nullable=False),
        sa.Column("risk_score", sa.Float(), nullable=False),
        sa.Column("risk_level", sa.String(length=16), nullable=False),
        sa.Column("decision_status", sa.String(length=32), nullable=False),
        sa.Column("is_fraud", sa.Boolean(), nullable=False),
        sa.Column("fraud_reason_tags", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column("explanation", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("review_note", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_transactions_created_at"), "transactions", ["created_at"], unique=False)
    op.create_index(op.f("ix_transactions_decision_status"), "transactions", ["decision_status"], unique=False)
    op.create_index(op.f("ix_transactions_device_id"), "transactions", ["device_id"], unique=False)
    op.create_index(op.f("ix_transactions_is_fraud"), "transactions", ["is_fraud"], unique=False)
    op.create_index(op.f("ix_transactions_merchant_category"), "transactions", ["merchant_category"], unique=False)
    op.create_index(op.f("ix_transactions_payment_method"), "transactions", ["payment_method"], unique=False)
    op.create_index(op.f("ix_transactions_risk_level"), "transactions", ["risk_level"], unique=False)
    op.create_index(op.f("ix_transactions_risk_score"), "transactions", ["risk_score"], unique=False)
    op.create_index(op.f("ix_transactions_transaction_type"), "transactions", ["transaction_type"], unique=False)
    op.create_index(op.f("ix_transactions_user_id"), "transactions", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_transactions_user_id"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_transaction_type"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_risk_score"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_risk_level"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_payment_method"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_merchant_category"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_is_fraud"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_device_id"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_decision_status"), table_name="transactions")
    op.drop_index(op.f("ix_transactions_created_at"), table_name="transactions")
    op.drop_table("transactions")

    op.drop_index(op.f("ix_alerts_transaction_id"), table_name="alerts")
    op.drop_index(op.f("ix_alerts_status"), table_name="alerts")
    op.drop_index(op.f("ix_alerts_severity"), table_name="alerts")
    op.drop_index(op.f("ix_alerts_created_at"), table_name="alerts")
    op.drop_table("alerts")

    op.drop_index(op.f("ix_admin_reviews_transaction_id"), table_name="admin_reviews")
    op.drop_index(op.f("ix_admin_reviews_reviewed_at"), table_name="admin_reviews")
    op.drop_index(op.f("ix_admin_reviews_action"), table_name="admin_reviews")
    op.drop_table("admin_reviews")
