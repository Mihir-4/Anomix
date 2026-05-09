import type { ModelInfo } from "../../api/types";

type ModelInfoPanelProps = {
  modelInfo: ModelInfo | null;
};

export function ModelInfoPanel({ modelInfo }: ModelInfoPanelProps) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Model Monitoring</p>
          <h2 className="panel-title-compact">Current Fraud Model</h2>
        </div>
      </div>
      {!modelInfo ? (
        <p className="empty-state">No trained model metadata available.</p>
      ) : (
        <>
          <div className="detail-grid detail-grid-dense">
            <div>
              <p className="detail-label">Version</p>
              <strong>{modelInfo.model_version}</strong>
            </div>
            <div>
              <p className="detail-label">Rows</p>
              <strong>{modelInfo.row_count.toLocaleString()}</strong>
            </div>
            <div>
              <p className="detail-label">Trained At</p>
              <strong>{new Date(modelInfo.trained_at).toLocaleString()}</strong>
            </div>
            <div>
              <p className="detail-label">Dataset</p>
              <strong>{modelInfo.dataset_path}</strong>
            </div>
            <div>
              <p className="detail-label">Split Strategy</p>
              <strong>{modelInfo.split_strategy}</strong>
            </div>
            <div>
              <p className="detail-label">Decision Threshold</p>
              <strong>{modelInfo.metrics.decision_threshold}</strong>
            </div>
            <div>
              <p className="detail-label">Train Rows / Users</p>
              <strong>
                {modelInfo.train_row_count.toLocaleString()} / {modelInfo.train_user_count}
              </strong>
            </div>
            <div>
              <p className="detail-label">Test Rows / Users</p>
              <strong>
                {modelInfo.test_row_count.toLocaleString()} / {modelInfo.test_user_count}
              </strong>
            </div>
          </div>

          <div className="metrics-grid metrics-grid-compact">
            <article className="mini-metric">
              <span>Precision</span>
              <strong>{modelInfo.metrics.precision}</strong>
            </article>
            <article className="mini-metric">
              <span>Recall</span>
              <strong>{modelInfo.metrics.recall}</strong>
            </article>
            <article className="mini-metric">
              <span>F1</span>
              <strong>{modelInfo.metrics.f1}</strong>
            </article>
            <article className="mini-metric">
              <span>ROC AUC</span>
              <strong>{modelInfo.metrics.roc_auc}</strong>
            </article>
            <article className="mini-metric">
              <span>PR AUC</span>
              <strong>{modelInfo.metrics.pr_auc}</strong>
            </article>
          </div>

          <div className="threshold-block threshold-block-compact">
            <p className="detail-label">Threshold Candidates</p>
            <div className="threshold-table-wrap">
              <table className="threshold-table">
                <thead>
                  <tr>
                    <th>Threshold</th>
                    <th>Precision</th>
                    <th>Recall</th>
                    <th>F1</th>
                  </tr>
                </thead>
                <tbody>
                  {modelInfo.threshold_report.candidates.map((candidate) => (
                    <tr
                      className={
                        candidate.threshold === modelInfo.threshold_report.selected_threshold
                          ? "table-row-active"
                          : ""
                      }
                      key={candidate.threshold}
                    >
                      <td>{candidate.threshold}</td>
                      <td>{candidate.precision}</td>
                      <td>{candidate.recall}</td>
                      <td>{candidate.f1}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </section>
  );
}
