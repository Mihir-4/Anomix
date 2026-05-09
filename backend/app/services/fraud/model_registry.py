from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from xgboost import XGBClassifier


@dataclass(slots=True)
class FraudModelArtifacts:
    model: XGBClassifier
    metadata: dict[str, Any]


class FraudModelRegistry:
    def __init__(self) -> None:
        self._artifacts_dir = Path(__file__).resolve().parents[3] / "ml" / "artifacts"
        self._model_path = self._artifacts_dir / "fraud_xgb.json"
        self._metadata_path = self._artifacts_dir / "fraud_xgb_metadata.json"

    def load(self) -> FraudModelArtifacts | None:
        if not self._model_path.exists() or not self._metadata_path.exists():
            return None

        model = XGBClassifier(enable_categorical=True)
        model.load_model(self._model_path)
        metadata = json.loads(self._metadata_path.read_text(encoding="utf-8"))
        return FraudModelArtifacts(model=model, metadata=metadata)

    def save(self, model: XGBClassifier, metadata: dict[str, Any]) -> None:
        self._artifacts_dir.mkdir(parents=True, exist_ok=True)
        model.save_model(self._model_path)
        self._metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")


fraud_model_registry = FraudModelRegistry()
