import type { ReviewHistoryItem } from "../../api/types";

type ReviewHistoryPanelProps = {
  items: ReviewHistoryItem[];
};

export function ReviewHistoryPanel({ items }: ReviewHistoryPanelProps) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Audit Trail</p>
          <h2 className="panel-title-compact">Review History</h2>
        </div>
      </div>
      <div className="list list-tight">
        {items.length === 0 ? <p className="empty-state">No admin review actions for this transaction yet.</p> : null}
        {items.map((item) => (
          <article className="list-item list-item-compact" key={item.id}>
            <div>
              <strong className="review-action">{item.action.replace("_", " ")}</strong>
              <p>{item.reviewed_by}</p>
            </div>
            <span className="review-time">{new Date(item.reviewed_at).toLocaleString()}</span>
          </article>
        ))}
      </div>
    </section>
  );
}
