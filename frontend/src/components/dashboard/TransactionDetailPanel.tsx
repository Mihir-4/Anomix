import type { ReviewAction, TransactionDetail } from "../../api/types";

type TransactionDetailPanelProps = {
  transaction: TransactionDetail | null;
  onReview: (action: ReviewAction) => void;
  isSubmitting: boolean;
};

export function TransactionDetailPanel({
  transaction,
  onReview,
  isSubmitting,
}: TransactionDetailPanelProps) {
  if (!transaction) {
    return (
      <section className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Transaction Detail</p>
            <h2>Select a Transaction</h2>
          </div>
        </div>
        <p className="empty-state">Choose a held transaction or a row from the live feed to inspect it.</p>
      </section>
    );
  }

  const canReview = transaction.decision_status === "held";
  const parsedExplanations = transaction.explanation.map((line) => parseExplanationLine(line));
  const increasingSignals = parsedExplanations.filter((item) => item.kind === "increase");
  const reducingSignals = parsedExplanations.filter((item) => item.kind === "decrease");
  const neutralSignals = parsedExplanations.filter((item) => item.kind === "neutral");

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Transaction Detail</p>
          <h2>{transaction.user_id}</h2>
        </div>
        <div className="detail-badges">
          <span className="risk-chip">{transaction.risk_level}</span>
          <span className="badge">{transaction.decision_status}</span>
        </div>
      </div>

      <div className="detail-grid">
        <div>
          <p className="detail-label">Amount</p>
          <strong>{transaction.currency} {transaction.amount.toLocaleString()}</strong>
        </div>
        <div>
          <p className="detail-label">Location</p>
          <strong>{transaction.city}, {transaction.country}</strong>
        </div>
        <div>
          <p className="detail-label">Payment</p>
          <strong>{transaction.payment_method}</strong>
        </div>
        <div>
          <p className="detail-label">Merchant</p>
          <strong>{transaction.merchant_category}</strong>
        </div>
        <div>
          <p className="detail-label">Device</p>
          <strong>{transaction.device_type} / {transaction.device_id}</strong>
        </div>
        <div>
          <p className="detail-label">Channel</p>
          <strong>{transaction.channel}</strong>
        </div>
        <div>
          <p className="detail-label">Failed Attempts</p>
          <strong>{transaction.failed_attempt_count}</strong>
        </div>
        <div>
          <p className="detail-label">Distance From Last Location</p>
          <strong>{Math.round(transaction.distance_from_last_location_km)} km</strong>
        </div>
      </div>

      <div className="explanation-block">
        <p className="detail-label">Fraud Signals</p>
        <div className="tag-row">
          {transaction.fraud_reason_tags.length > 0
            ? transaction.fraud_reason_tags.map((tag) => (
                <span className="signal-tag" key={tag}>
                  {tag}
                </span>
              ))
            : <span className="signal-tag signal-tag-muted">baseline</span>}
        </div>
      </div>

      <div className="explanation-block">
        <p className="detail-label">Model Explanation</p>
        <div className="explanation-panels">
          <div className="explanation-card explanation-card-risk">
            <p className="detail-label">Increased Risk</p>
            {increasingSignals.length > 0 ? (
              <ul className="explanation-list explanation-list-plain">
                {increasingSignals.map((item) => (
                  <li key={item.original}>
                    <span className="explanation-value explanation-value-risk">{item.valueText}</span> {item.label}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="empty-state">No strong upward contributors.</p>
            )}
          </div>
          <div className="explanation-card explanation-card-safe">
            <p className="detail-label">Reduced Risk</p>
            {reducingSignals.length > 0 ? (
              <ul className="explanation-list explanation-list-plain">
                {reducingSignals.map((item) => (
                  <li key={item.original}>
                    <span className="explanation-value explanation-value-safe">{item.valueText}</span> {item.label}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="empty-state">No strong downward contributors.</p>
            )}
          </div>
        </div>
        {neutralSignals.length > 0 ? (
          <ul className="explanation-list">
            {neutralSignals.map((item) => (
              <li key={item.original}>{item.label}</li>
            ))}
          </ul>
        ) : null}
      </div>

      <div className="detail-grid detail-grid-compact">
        <div>
          <p className="detail-label">Txn Count 1H</p>
          <strong>{transaction.txn_count_1h}</strong>
        </div>
        <div>
          <p className="detail-label">Txn Count 24H</p>
          <strong>{transaction.txn_count_24h}</strong>
        </div>
        <div>
          <p className="detail-label">Avg Amount 24H</p>
          <strong>{transaction.currency} {transaction.avg_amount_24h.toLocaleString()}</strong>
        </div>
        <div>
          <p className="detail-label">Since Last Txn</p>
          <strong>{transaction.time_since_last_txn_seconds}s</strong>
        </div>
      </div>

      <div className="button-row top-gap">
        <button
          className="primary-button"
          disabled={!canReview || isSubmitting}
          onClick={() => onReview("approve")}
          type="button"
        >
          Approve
        </button>
        <button
          className="secondary-button"
          disabled={!canReview || isSubmitting}
          onClick={() => onReview("reject")}
          type="button"
        >
          Reject
        </button>
        <button
          className="danger-button"
          disabled={!canReview || isSubmitting}
          onClick={() => onReview("mark_fraud")}
          type="button"
        >
          Mark Fraud
        </button>
      </div>
    </section>
  );
}

type ParsedExplanation = {
  original: string;
  label: string;
  valueText: string;
  kind: "increase" | "decrease" | "neutral";
};

function parseExplanationLine(line: string): ParsedExplanation {
  const modelContributionMatch = line.match(/^Model contribution:\s(.+?)\s\(([+-]\d+\.\d+)\)$/);
  if (!modelContributionMatch) {
    return {
      original: line,
      label: line,
      valueText: "",
      kind: "neutral",
    };
  }

  const [, label, valueText] = modelContributionMatch;
  const numericValue = Number(valueText);

  return {
    original: line,
    label,
    valueText,
    kind: numericValue >= 0 ? "increase" : "decrease",
  };
}
