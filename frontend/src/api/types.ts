export type Transaction = {
  id: string;
  created_at: string;
  user_id: string;
  amount: number;
  currency: string;
  transaction_type: string;
  payment_method: string;
  merchant_category: string;
  city: string;
  country: string;
  risk_score: number;
  risk_level: string;
  decision_status: string;
  is_fraud: boolean;
  fraud_reason_tags: string[];
};

export type TransactionDetail = Transaction & {
  device_id: string;
  device_type: string;
  ip_address: string;
  channel: string;
  status: string;
  failed_attempt_count: number;
  old_balance_origin: number;
  new_balance_origin: number;
  old_balance_destination: number;
  new_balance_destination: number;
  time_since_last_txn_seconds: number;
  txn_count_1h: number;
  txn_count_24h: number;
  avg_amount_24h: number;
  distance_from_last_location_km: number;
  model_version: string;
  explanation: string[];
};

export type TransactionSummary = {
  total_transactions: number;
  fraud_count: number;
  marked_fraud_count: number;
  held_count: number;
  approved_count: number;
  rejected_count: number;
};

export type TransactionsResponse = {
  items: Transaction[];
  summary: TransactionSummary;
};

export type AlertItem = {
  id: string;
  transaction_id: string;
  user_id: string;
  severity: string;
  status: string;
  title: string;
  created_at: string;
  amount: number;
  currency: string;
  transaction_type: string;
  city: string;
  country: string;
  risk_score: number;
};

export type AlertsResponse = {
  items: AlertItem[];
};

export type GeneratorState = {
  is_running: boolean;
  interval_ms: number;
  batch_size: number;
  generated_count: number;
};

export type ReviewAction = "approve" | "reject" | "mark_fraud";

export type ReviewActionResponse = {
  transaction: Transaction;
};

export type ReviewHistoryItem = {
  id: string;
  transaction_id: string;
  action: string;
  reviewed_by: string;
  review_note: string | null;
  reviewed_at: string;
};

export type ReviewHistoryResponse = {
  items: ReviewHistoryItem[];
};

export type ModelMetrics = {
  roc_auc: number;
  pr_auc: number;
  precision: number;
  recall: number;
  f1: number;
  decision_threshold: number;
};

export type ThresholdCandidate = {
  threshold: number;
  precision: number;
  recall: number;
  f1: number;
};

export type ThresholdReport = {
  selected_threshold: number;
  candidates: ThresholdCandidate[];
};

export type ModelInfo = {
  model_version: string;
  trained_at: string;
  dataset_path: string;
  row_count: number;
  train_row_count: number;
  test_row_count: number;
  train_user_count: number;
  test_user_count: number;
  split_strategy: string;
  feature_columns: string[];
  categorical_columns: string[];
  metrics: ModelMetrics;
  threshold_report: ThresholdReport;
};
