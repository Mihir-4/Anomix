from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
from xgboost import XGBClassifier

from app.services.fraud.features import CATEGORICAL_COLUMNS, FEATURE_COLUMNS, build_feature_frame
from app.services.fraud.model_registry import fraud_model_registry
from ml.training_config import ARTIFACTS_DIR, DEFAULT_DATASET_PATH


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train the XGBoost fraud model.")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET_PATH,
        help="Path to the synthetic dataset CSV.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    dataset_path = args.dataset
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    frame = pd.read_csv(dataset_path)
    model_frame = _prepare_training_frame(frame)
    target = frame["is_fraud"].astype(int)
    user_groups = frame["user_id"].astype(str)
    train_indices, test_indices = next(
        GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(model_frame, target, groups=user_groups)
    )
    x_train = model_frame.iloc[train_indices]
    x_test = model_frame.iloc[test_indices]
    y_train = target.iloc[train_indices]
    y_test = target.iloc[test_indices]
    train_users = user_groups.iloc[train_indices].nunique()
    test_users = user_groups.iloc[test_indices].nunique()

    scale_pos_weight = max((len(y_train) - int(y_train.sum())) / max(int(y_train.sum()), 1), 1.0)
    model = XGBClassifier(
        n_estimators=250,
        max_depth=6,
        learning_rate=0.08,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="binary:logistic",
        eval_metric="logloss",
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        enable_categorical=True,
    )
    model.fit(x_train, y_train)

    probabilities = model.predict_proba(x_test)[:, 1]
    threshold_report = _build_threshold_report(y_test.to_numpy(), probabilities)
    selected_threshold = threshold_report["selected_threshold"]
    predictions = (probabilities >= selected_threshold).astype(int)
    metrics = {
        "roc_auc": round(float(roc_auc_score(y_test, probabilities)), 4),
        "pr_auc": round(float(average_precision_score(y_test, probabilities)), 4),
        "precision": round(float(precision_score(y_test, predictions, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, predictions, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, predictions, zero_division=0)), 4),
        "decision_threshold": round(float(selected_threshold), 2),
    }

    metadata = {
        "model_version": f"v1-xgb-{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}",
        "trained_at": datetime.now(UTC).isoformat(),
        "dataset_path": str(dataset_path),
        "row_count": int(len(frame)),
        "train_row_count": int(len(x_train)),
        "test_row_count": int(len(x_test)),
        "train_user_count": int(train_users),
        "test_user_count": int(test_users),
        "split_strategy": "group_shuffle_by_user",
        "feature_columns": FEATURE_COLUMNS,
        "categorical_columns": CATEGORICAL_COLUMNS,
        "metrics": metrics,
        "threshold_report": threshold_report,
    }

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    fraud_model_registry.save(model, metadata)
    (ARTIFACTS_DIR / "last_training_metrics.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print("Training complete.")
    print(json.dumps(metadata, indent=2))


def _prepare_training_frame(frame: pd.DataFrame) -> pd.DataFrame:
    records = []
    for record in frame.to_dict(orient="records"):
        record["device_trusted"] = not bool(record["fraud_reason_tags"]) or "new_device" not in _parse_listish(
            record["fraud_reason_tags"]
        )
        records.append(record)
    return build_feature_frame(records)


def _build_threshold_report(y_true: np.ndarray, probabilities: np.ndarray) -> dict:
    candidate_thresholds = np.arange(0.3, 0.8, 0.05)
    candidates: list[dict] = []

    for threshold in candidate_thresholds:
        predictions = (probabilities >= threshold).astype(int)
        precision = float(precision_score(y_true, predictions, zero_division=0))
        recall = float(recall_score(y_true, predictions, zero_division=0))
        f1 = float(f1_score(y_true, predictions, zero_division=0))
        candidates.append(
            {
                "threshold": round(float(threshold), 2),
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "f1": round(f1, 4),
            }
        )

    eligible = [item for item in candidates if item["recall"] >= 0.8]
    if eligible:
        selected = max(eligible, key=lambda item: (item["f1"], item["precision"]))
    else:
        selected = max(candidates, key=lambda item: item["f1"])

    return {
        "selected_threshold": selected["threshold"],
        "candidates": candidates,
    }


def _parse_listish(value) -> list[str]:
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return []
        if stripped.startswith("[") and stripped.endswith("]"):
            try:
                parsed = json.loads(stripped.replace("'", '"'))
                if isinstance(parsed, list):
                    return [str(item) for item in parsed]
            except json.JSONDecodeError:
                pass
        return [item.strip() for item in stripped.split(",") if item.strip()]
    return []


if __name__ == "__main__":
    main()
