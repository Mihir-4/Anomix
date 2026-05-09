import random
import uuid
from collections import defaultdict
from datetime import UTC, datetime

from app.services.fraud.scoring import fraud_scoring_service
from app.services.generator.catalog import (
    CHANNELS,
    DEVICE_TYPES,
    FOREIGN_CITIES,
    MERCHANT_CATEGORIES,
    PAYMENT_METHODS,
    TRANSACTION_TYPES,
    USER_HOME_CITIES,
)


class SyntheticTransactionFactory:
    def __init__(self) -> None:
        self._users = [f"user_{index:03d}" for index in range(1, 31)]
        self._trusted_devices: dict[str, set[str]] = defaultdict(set)
        self._last_seen: dict[str, dict] = {}
        self._balances: dict[str, float] = {user: random.uniform(50000, 250000) for user in self._users}

    def create(self) -> dict:
        user_id = random.choice(self._users)
        home_city, home_country = random.choice(USER_HOME_CITIES)
        previous = self._last_seen.get(user_id)
        now = datetime.now(UTC)

        simulation = self._build_simulation_profile()
        is_fraud_injected = simulation["is_fraud"]
        city, country = self._pick_location(home_city, home_country, simulation["location_profile"])
        device_id = self._pick_device(user_id, simulation["device_profile"])
        device_trusted = device_id in self._trusted_devices[user_id]
        amount = self._pick_amount(simulation["amount_profile"])
        avg_amount_24h = self._pick_avg_amount(previous, amount, simulation["amount_profile"])
        txn_count_1h = self._pick_txn_count_1h(simulation["velocity_profile"])
        txn_count_24h = txn_count_1h + random.randint(1, 14)
        failed_attempt_count = self._pick_failed_attempts(simulation["failure_profile"])
        distance_from_last_location_km = self._pick_distance(previous, city, country, simulation["location_profile"])
        time_since_last_txn_seconds = self._pick_time_since_last(previous, simulation["velocity_profile"])

        inference_payload = {
            "amount": amount,
            "avg_amount_24h": avg_amount_24h,
            "distance_from_last_location_km": distance_from_last_location_km,
            "txn_count_1h": txn_count_1h,
            "txn_count_24h": txn_count_24h,
            "failed_attempt_count": failed_attempt_count,
            "time_since_last_txn_seconds": time_since_last_txn_seconds,
            "old_balance_origin": 0.0,
            "new_balance_origin": 0.0,
            "old_balance_destination": 0.0,
            "new_balance_destination": 0.0,
            "device_trusted": device_trusted,
            "status": "success",
            "transaction_type": random.choice(TRANSACTION_TYPES),
            "payment_method": random.choice(PAYMENT_METHODS),
            "merchant_category": random.choice(MERCHANT_CATEGORIES),
            "device_type": random.choice(DEVICE_TYPES),
            "channel": random.choice(CHANNELS),
            "city": city,
            "country": country,
        }

        simulator_evaluation = fraud_scoring_service.evaluate_rules(
            {
                "amount": amount,
                "avg_amount_24h": avg_amount_24h,
                "distance_from_last_location_km": distance_from_last_location_km,
                "txn_count_1h": txn_count_1h,
                "failed_attempt_count": failed_attempt_count,
                "device_trusted": device_trusted,
            }
        )

        simulator_label = self._resolve_simulator_label(
            simulation=simulation,
            baseline_risk_score=simulator_evaluation.risk_score,
        )

        if not device_trusted:
            self._trusted_devices[user_id].add(device_id)

        old_balance_origin = round(self._balances[user_id], 2)
        new_balance_origin = round(max(old_balance_origin - amount, 0), 2)
        self._balances[user_id] = new_balance_origin
        inference_payload["old_balance_origin"] = old_balance_origin
        inference_payload["new_balance_origin"] = new_balance_origin
        inference_payload["old_balance_destination"] = round(random.uniform(20000, 400000), 2)
        inference_payload["new_balance_destination"] = round(random.uniform(20000, 400000), 2)

        evaluation = fraud_scoring_service.evaluate(inference_payload)

        transaction = {
            "id": str(uuid.uuid4()),
            "created_at": now.isoformat(),
            "user_id": user_id,
            "amount": round(amount, 2),
            "currency": "INR",
            "transaction_type": inference_payload["transaction_type"],
            "payment_method": inference_payload["payment_method"],
            "merchant_category": inference_payload["merchant_category"],
            "city": city,
            "country": country,
            "device_id": device_id,
            "device_type": inference_payload["device_type"],
            "ip_address": f"10.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            "channel": inference_payload["channel"],
            "status": "failed" if failed_attempt_count and random.random() < 0.25 else "success",
            "failed_attempt_count": failed_attempt_count,
            "old_balance_origin": old_balance_origin,
            "new_balance_origin": new_balance_origin,
            "old_balance_destination": inference_payload["old_balance_destination"],
            "new_balance_destination": inference_payload["new_balance_destination"],
            "time_since_last_txn_seconds": time_since_last_txn_seconds,
            "txn_count_1h": txn_count_1h,
            "txn_count_24h": txn_count_24h,
            "avg_amount_24h": avg_amount_24h,
            "distance_from_last_location_km": distance_from_last_location_km,
            "risk_score": evaluation.risk_score,
            "risk_level": evaluation.risk_level,
            "decision_status": evaluation.decision_status,
            "is_fraud": simulator_label,
            "fraud_reason_tags": simulator_evaluation.fraud_reason_tags,
            "model_version": evaluation.model_version,
            "explanation": evaluation.explanation if evaluation.fraud_reason_tags else simulator_evaluation.explanation,
        }

        self._last_seen[user_id] = {
            "amount": amount,
            "city": city,
            "country": country,
        }
        return transaction

    def _build_simulation_profile(self) -> dict:
        roll = random.random()
        if roll < 0.10:
            return {
                "is_fraud": True,
                "amount_profile": "high",
                "location_profile": "impossible_travel",
                "device_profile": "new",
                "velocity_profile": "high",
                "failure_profile": "high",
            }
        if roll < 0.18:
            return {
                "is_fraud": True,
                "amount_profile": "moderate_high",
                "location_profile": "cross_city",
                "device_profile": "mixed",
                "velocity_profile": "medium_high",
                "failure_profile": "medium",
            }
        if roll < 0.27:
            return {
                "is_fraud": False,
                "amount_profile": "high_but_normal",
                "location_profile": "travel_but_plausible",
                "device_profile": "trusted",
                "velocity_profile": "medium",
                "failure_profile": "low",
            }
        if roll < 0.36:
            return {
                "is_fraud": False,
                "amount_profile": "moderate",
                "location_profile": "local",
                "device_profile": "new",
                "velocity_profile": "medium",
                "failure_profile": "medium",
            }
        return {
            "is_fraud": False,
            "amount_profile": "normal",
            "location_profile": "mostly_local",
            "device_profile": "mixed",
            "velocity_profile": "low",
            "failure_profile": "low",
        }

    def _resolve_simulator_label(self, simulation: dict, baseline_risk_score: float) -> bool:
        if simulation["is_fraud"]:
            return baseline_risk_score >= 0.45 or random.random() < 0.85
        if baseline_risk_score >= 0.85:
            return random.random() < 0.25
        if baseline_risk_score >= 0.70:
            return random.random() < 0.12
        return False

    def _pick_location(self, home_city: str, home_country: str, profile: str) -> tuple[str, str]:
        if profile == "impossible_travel":
            return random.choice(FOREIGN_CITIES)
        if profile == "travel_but_plausible":
            return random.choice(USER_HOME_CITIES + FOREIGN_CITIES[:2])
        if profile == "cross_city":
            return random.choice(USER_HOME_CITIES)
        if profile == "local":
            return home_city, home_country
        if random.random() < 0.85:
            return home_city, home_country
        return random.choice(USER_HOME_CITIES)

    def _pick_device(self, user_id: str, profile: str) -> str:
        trusted = list(self._trusted_devices[user_id])
        if profile == "trusted" and trusted:
            return random.choice(trusted)
        if profile == "mixed" and trusted and random.random() < 0.65:
            return random.choice(trusted)
        if trusted and random.random() < 0.35:
            return random.choice(trusted)
        return f"device_{uuid.uuid4().hex[:8]}"

    def _pick_amount(self, profile: str) -> float:
        if profile == "high":
            return random.uniform(50000, 180000)
        if profile == "moderate_high":
            return random.uniform(20000, 90000)
        if profile == "high_but_normal":
            return random.uniform(15000, 70000)
        if profile == "moderate":
            return random.uniform(3000, 20000)
        return random.uniform(200, 12000)

    def _pick_avg_amount(self, previous: dict | None, amount: float, profile: str) -> float:
        if previous is None:
            baseline = random.uniform(1500, 6000)
        else:
            baseline = max(previous["amount"], 1000) * random.uniform(0.85, 1.2)
        if profile == "high":
            return round(baseline * random.uniform(0.6, 1.0), 2)
        if profile == "high_but_normal":
            return round(max(amount * random.uniform(0.7, 1.1), baseline), 2)
        if profile == "moderate_high":
            return round(max(baseline, amount * random.uniform(0.5, 0.9)), 2)
        return round(baseline, 2)

    def _pick_txn_count_1h(self, profile: str) -> int:
        if profile == "high":
            return random.randint(6, 10)
        if profile == "medium_high":
            return random.randint(3, 7)
        if profile == "medium":
            return random.randint(2, 5)
        return random.randint(0, 3)

    def _pick_failed_attempts(self, profile: str) -> int:
        if profile == "high":
            return random.randint(3, 6)
        if profile == "medium":
            return random.randint(1, 3)
        return random.randint(0, 1)

    def _pick_distance(self, previous: dict | None, city: str, country: str, profile: str) -> float:
        if previous is None:
            return 0.0
        if profile == "impossible_travel" and previous["country"] != country:
            return random.uniform(4500, 7600)
        if profile == "travel_but_plausible":
            return random.uniform(600, 2200)
        if previous["city"] != city:
            return random.uniform(50, 1200)
        return random.uniform(0, 15)

    def _pick_time_since_last(self, previous: dict | None, profile: str) -> int:
        if previous is None:
            return random.randint(600, 7200)
        if profile == "high":
            return random.randint(30, 300)
        if profile == "medium_high":
            return random.randint(180, 1200)
        return random.randint(900, 28800)


synthetic_transaction_factory = SyntheticTransactionFactory()
