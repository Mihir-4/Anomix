from dataclasses import dataclass

import xgboost as xgb

from app.core.config import settings
from app.services.fraud.features import FEATURE_LABELS, FEATURE_COLUMNS, build_feature_frame
from app.services.fraud.model_registry import fraud_model_registry


@dataclass(slots=True)
class FraudEvaluation:
    risk_score: float
    risk_level: str
    decision_status: str
    fraud_reason_tags: list[str]
    explanation: list[str]
    model_version: str


class FraudScoringService:
    def __init__(self) -> None:
        self._cached_artifacts = None

    def evaluate_rules(self, payload: dict) -> FraudEvaluation:
        score, reasons = self._baseline_score_and_reasons(payload)
        return self._to_evaluation(score=score, reasons=reasons, model_version=settings.model_version)

    def evaluate(self, payload: dict) -> FraudEvaluation:
        reasons = self._derive_reason_tags(payload)
        artifacts = self._get_model_artifacts()
        if artifacts is None:
            score, _ = self._baseline_score_and_reasons(payload)
            return self._to_evaluation(score=score, reasons=reasons, model_version=settings.model_version)

        feature_frame = build_feature_frame([payload])
        score = float(artifacts.model.predict_proba(feature_frame)[0][1])
        explanation = self._build_model_explanation(
            feature_frame=feature_frame,
            reasons=reasons,
            metadata=artifacts.metadata,
            model=artifacts.model,
        )
        return self._to_evaluation(
            score=score,
            reasons=reasons,
            model_version=artifacts.metadata["model_version"],
            explanation=explanation,
        )

    def _get_model_artifacts(self):
        if self._cached_artifacts is None:
            self._cached_artifacts = fraud_model_registry.load()
        return self._cached_artifacts

    def _baseline_score_and_reasons(self, payload: dict) -> tuple[float, list[str]]:
        reasons = self._derive_reason_tags(payload)
        score = 0.05

        if "geo_anomaly" in reasons:
            score += 0.45
        if "velocity_risk" in reasons:
            score += 0.2
        if "repeated_failures" in reasons:
            score += 0.15
        if "amount_spike" in reasons:
            score += 0.2
        if "new_device" in reasons:
            score += 0.1

        return min(score, 0.99), reasons

    def _derive_reason_tags(self, payload: dict) -> list[str]:
        reasons: list[str] = []

        if payload["distance_from_last_location_km"] > 4000:
            reasons.append("geo_anomaly")
        if payload["txn_count_1h"] >= 5:
            reasons.append("velocity_risk")
        if payload["failed_attempt_count"] >= 3:
            reasons.append("repeated_failures")
        if payload["amount"] > max(payload["avg_amount_24h"] * 4, 50000):
            reasons.append("amount_spike")
        if payload["device_trusted"] is False:
            reasons.append("new_device")
        return reasons

    def _build_model_explanation(self, feature_frame, reasons: list[str], metadata: dict, model) -> list[str]:
        try:
            booster = model.get_booster()
            dmatrix = xgb.DMatrix(feature_frame, enable_categorical=True)
            contributions = booster.predict(dmatrix, pred_contribs=True)[0]
            ranked: list[tuple[str, float]] = []
            for index, feature_name in enumerate(FEATURE_COLUMNS):
                contribution = float(contributions[index])
                if abs(contribution) < 0.01:
                    continue
                ranked.append((feature_name, contribution))
            ranked.sort(key=lambda item: abs(item[1]), reverse=True)
            explanation = [
                f"Model contribution: {FEATURE_LABELS.get(name, name)} ({value:+.3f})"
                for name, value in ranked[:4]
            ]
            if explanation:
                threshold = metadata.get("metrics", {}).get("decision_threshold")
                if threshold is not None:
                    explanation.append(f"Decision threshold used: {threshold}")
                return explanation
        except Exception:
            pass

        heuristic = [f"Signal: {reason}" for reason in reasons]
        if heuristic:
            return heuristic
        return ["Signal: behavior within baseline"]

    def _to_evaluation(
        self,
        score: float,
        reasons: list[str],
        model_version: str,
        explanation: list[str] | None = None,
    ) -> FraudEvaluation:
        if score >= 0.85:
            risk_level = "extreme"
            decision_status = "held"
        elif score >= 0.70:
            risk_level = "high"
            decision_status = "held"
        elif score >= 0.40:
            risk_level = "medium"
            decision_status = "monitored"
        else:
            risk_level = "low"
            decision_status = "approved"

        if explanation is None:
            explanation = [f"Signal: {reason}" for reason in reasons] or ["Signal: behavior within baseline"]
        return FraudEvaluation(
            risk_score=round(score, 2),
            risk_level=risk_level,
            decision_status=decision_status,
            fraud_reason_tags=reasons,
            explanation=explanation,
            model_version=model_version,
        )


fraud_scoring_service = FraudScoringService()
