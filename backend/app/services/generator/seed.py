from app.services.generator.synthetic import synthetic_transaction_factory


def generate_initial_transactions(count: int = 15) -> list[dict]:
    return [synthetic_transaction_factory.create() for _ in range(count)]
