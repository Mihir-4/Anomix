import type { AlertItem } from "../../api/types";

type AlertsPanelProps = {
  alerts: AlertItem[];
};

export function AlertsPanel({ alerts }: AlertsPanelProps) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Alerts</p>
          <h2>Held Transactions</h2>
        </div>
      </div>
      <div className="list">
        {alerts.length === 0 ? <p className="empty-state">No active alerts.</p> : null}
        {alerts.map((alert) => (
          <article className="list-item" key={alert.id}>
            <div>
              <strong>{alert.title}</strong>
              <p>
                {alert.currency ?? "INR"} {(alert.amount ?? 0).toLocaleString()} | {alert.city ?? "unknown"},{" "}
                {alert.country ?? "unknown"} | {alert.transaction_type ?? "unknown"}
              </p>
              <p>
                risk {alert.risk_score ?? "-"} | {alert.severity} | {alert.status}
              </p>
            </div>
            <span>{new Date(alert.created_at).toLocaleTimeString()}</span>
          </article>
        ))}
      </div>
    </section>
  );
}
