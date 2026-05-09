import type { Transaction } from "../../api/types";

type TransactionsTableProps = {
  transactions: Transaction[];
  selectedId: string | null;
  onSelect: (transactionId: string) => void;
};

export function TransactionsTable({ transactions, selectedId, onSelect }: TransactionsTableProps) {
  const decisionClass = (decisionStatus: string) => {
    if (decisionStatus === "approved") return "status-chip status-approved";
    if (decisionStatus === "held") return "status-chip status-held";
    if (decisionStatus === "rejected") return "status-chip status-rejected";
    if (decisionStatus === "marked_fraud") return "status-chip status-fraud";
    return "status-chip";
  };

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Live Feed</p>
          <h2>Recent Transactions</h2>
        </div>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>User</th>
              <th>Amount</th>
              <th>Type</th>
              <th>Method</th>
              <th>Location</th>
              <th>Risk</th>
              <th>Decision</th>
            </tr>
          </thead>
          <tbody>
            {transactions.map((transaction) => (
              <tr
                className={selectedId === transaction.id ? "table-row-active" : ""}
                key={transaction.id}
                onClick={() => onSelect(transaction.id)}
              >
                <td>{new Date(transaction.created_at).toLocaleTimeString()}</td>
                <td>{transaction.user_id}</td>
                <td>
                  {transaction.currency} {transaction.amount.toLocaleString()}
                </td>
                <td>{transaction.transaction_type}</td>
                <td>{transaction.payment_method}</td>
                <td>
                  {transaction.city}, {transaction.country}
                </td>
                <td>{transaction.risk_score}</td>
                <td>
                  <span className={decisionClass(transaction.decision_status)}>{transaction.decision_status}</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
