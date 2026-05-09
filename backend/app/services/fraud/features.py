from __future__ import annotations

from typing import Any

import pandas as pd

FEATURE_COLUMNS = [
    "amount",
    "avg_amount_24h",
    "distance_from_last_location_km",
    "txn_count_1h",
    "txn_count_24h",
    "failed_attempt_count",
    "time_since_last_txn_seconds",
    "old_balance_origin",
    "new_balance_origin",
    "old_balance_destination",
    "new_balance_destination",
    "device_trusted",
    "status",
    "transaction_type",
    "payment_method",
    "merchant_category",
    "device_type",
    "channel",
    "city",
    "country",
]

CATEGORICAL_COLUMNS = [
    "status",
    "transaction_type",
    "payment_method",
    "merchant_category",
    "device_type",
    "channel",
    "city",
    "country",
]

FEATURE_LABELS = {
    "amount": "Amount",
    "avg_amount_24h": "Average amount 24H",
    "distance_from_last_location_km": "Distance from last location",
    "txn_count_1h": "Transaction count 1H",
    "txn_count_24h": "Transaction count 24H",
    "failed_attempt_count": "Failed attempts",
    "time_since_last_txn_seconds": "Time since last transaction",
    "old_balance_origin": "Origin balance before transaction",
    "new_balance_origin": "Origin balance after transaction",
    "old_balance_destination": "Destination balance before transaction",
    "new_balance_destination": "Destination balance after transaction",
    "device_trusted": "Trusted device",
    "status": "Transaction status",
    "transaction_type": "Transaction type",
    "payment_method": "Payment method",
    "merchant_category": "Merchant category",
    "device_type": "Device type",
    "channel": "Channel",
    "city": "City",
    "country": "Country",
}


def build_feature_payload(raw: dict[str, Any]) -> dict[str, Any]:
    payload = {column: raw[column] for column in FEATURE_COLUMNS}
    payload["device_trusted"] = int(bool(payload["device_trusted"]))
    return payload


def build_feature_frame(records: list[dict[str, Any]]) -> pd.DataFrame:
    frame = pd.DataFrame([build_feature_payload(record) for record in records], columns=FEATURE_COLUMNS)
    frame["device_trusted"] = frame["device_trusted"].astype(int)
    for column in CATEGORICAL_COLUMNS:
        frame[column] = frame[column].astype("category")
    return frame
