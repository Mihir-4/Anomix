import type { TransactionSummary } from "../../api/types";

type SummaryCardsProps = {
  summary: TransactionSummary;
};

export function SummaryCards({ summary }: SummaryCardsProps) {
  const items = [
    { label: "Total", value: summary.total_transactions },
    { label: "Fraud", value: summary.fraud_count },
    { label: "Marked Fraud", value: summary.marked_fraud_count },
    { label: "Held", value: summary.held_count },
    { label: "Approved", value: summary.approved_count },
    { label: "Rejected", value: summary.rejected_count },
  ];

  return (
    <section className="card-grid">
      {items.map((item) => (
        <article className="metric-card" key={item.label}>
          <span>{item.label}</span>
          <strong>{item.value}</strong>
        </article>
      ))}
    </section>
  );
}
