import { useState } from "react";

import type { Transaction } from "../../api/types";

type HeldQueueProps = {
  items: Transaction[];
  selectedId: string | null;
  onSelect: (transactionId: string) => void;
};

export function HeldQueue({ items, selectedId, onSelect }: HeldQueueProps) {
  const [expanded, setExpanded] = useState(false);
  const visibleItems = expanded ? items : items.slice(0, 3);

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Review Queue</p>
          <h2>Held Transactions</h2>
        </div>
      </div>
      <div className="list">
        {items.length === 0 ? <p className="empty-state">No held transactions right now.</p> : null}
        {visibleItems.map((item) => (
          <button
            key={item.id}
            className={`queue-item ${selectedId === item.id ? "queue-item-active" : ""}`}
            onClick={() => onSelect(item.id)}
            type="button"
          >
            <div>
              <strong>{item.user_id}</strong>
              <p>
                {item.city}, {item.country} | {item.transaction_type}
              </p>
            </div>
            <div className="queue-meta">
              <span>{item.currency} {item.amount.toLocaleString()}</span>
              <span className="risk-chip">{item.risk_level}</span>
            </div>
          </button>
        ))}
        {items.length > 3 ? (
          <button
            className="show-more-button"
            onClick={() => setExpanded((value) => !value)}
            type="button"
          >
            {expanded ? "Show less" : `Show more (${items.length - 3})`}
          </button>
        ) : null}
      </div>
    </section>
  );
}
