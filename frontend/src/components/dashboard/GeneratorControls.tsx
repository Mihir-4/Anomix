import type { GeneratorState } from "../../api/types";

type GeneratorControlsProps = {
  state: GeneratorState | null;
  connectionStatus: "connecting" | "connected" | "reconnecting" | "disconnected";
  onStart: () => void;
  onStop: () => void;
};

export function GeneratorControls({ state, connectionStatus, onStart, onStop }: GeneratorControlsProps) {
  const connectionLabel =
    connectionStatus === "connected"
      ? "Live connected"
      : connectionStatus === "connecting"
        ? "Connecting"
        : connectionStatus === "reconnecting"
          ? "Reconnecting"
          : "Disconnected";

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Stream Control</p>
          <h2>Transaction Generator</h2>
        </div>
        <span className={state?.is_running ? "badge badge-live" : "badge"}>
          {state?.is_running ? "Running" : "Stopped"}
        </span>
      </div>
      <p className="panel-copy">
        Interval: {state?.interval_ms ?? 1000} ms | Batch: {state?.batch_size ?? 1} | Generated: {state?.generated_count ?? 0}
      </p>
      <p className="panel-copy">
        Live stream: <span className={`connection-chip connection-${connectionStatus}`}>{connectionLabel}</span>
      </p>
      <div className="button-row">
        <button className="primary-button" onClick={onStart} type="button">
          Start Stream
        </button>
        <button className="secondary-button" onClick={onStop} type="button">
          Stop Stream
        </button>
      </div>
    </section>
  );
}
