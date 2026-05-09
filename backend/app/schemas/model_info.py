from pydantic import BaseModel


class ModelMetrics(BaseModel):
    roc_auc: float
    pr_auc: float
    precision: float
    recall: float
    f1: float
    decision_threshold: float


class ThresholdCandidate(BaseModel):
    threshold: float
    precision: float
    recall: float
    f1: float


class ThresholdReport(BaseModel):
    selected_threshold: float
    candidates: list[ThresholdCandidate]


class ModelInfoResponse(BaseModel):
    model_version: str
    trained_at: str
    dataset_path: str
    row_count: int
    train_row_count: int
    test_row_count: int
    train_user_count: int
    test_user_count: int
    split_strategy: str
    feature_columns: list[str]
    categorical_columns: list[str]
    metrics: ModelMetrics
    threshold_report: ThresholdReport
