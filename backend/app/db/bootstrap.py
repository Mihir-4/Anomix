from sqlalchemy import inspect

from app.db.session import engine
from app.models import AdminReview, Alert, Transaction  # noqa: F401
from app.services.generator.seed import generate_initial_transactions
from app.services.transactions.store import transaction_store


def seed_demo_state() -> None:
    inspector = inspect(engine)
    if not inspector.has_table("transactions"):
        return
    if transaction_store.has_data():
        return
    for transaction in generate_initial_transactions():
        transaction_store.insert(transaction)
