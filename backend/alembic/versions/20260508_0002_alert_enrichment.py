"""enrich alerts

Revision ID: 20260508_0002
Revises: 20260508_0001
Create Date: 2026-05-08 00:20:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260508_0002"
down_revision = "20260508_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("alerts", sa.Column("user_id", sa.String(length=64), nullable=True))
    op.add_column("alerts", sa.Column("amount", sa.Float(), nullable=True))
    op.add_column("alerts", sa.Column("currency", sa.String(length=8), nullable=True))
    op.add_column("alerts", sa.Column("transaction_type", sa.String(length=32), nullable=True))
    op.add_column("alerts", sa.Column("city", sa.String(length=64), nullable=True))
    op.add_column("alerts", sa.Column("country", sa.String(length=64), nullable=True))
    op.add_column("alerts", sa.Column("risk_score", sa.Float(), nullable=True))
    op.create_index(op.f("ix_alerts_user_id"), "alerts", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_alerts_user_id"), table_name="alerts")
    op.drop_column("alerts", "risk_score")
    op.drop_column("alerts", "country")
    op.drop_column("alerts", "city")
    op.drop_column("alerts", "transaction_type")
    op.drop_column("alerts", "currency")
    op.drop_column("alerts", "amount")
    op.drop_column("alerts", "user_id")
