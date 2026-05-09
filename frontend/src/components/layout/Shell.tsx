import type { ReactNode } from "react";

type ShellProps = {
  children: ReactNode;
};

export function Shell({ children }: ShellProps) {
  return (
    <div className="shell">
      <aside className="sidebar">
        <p className="eyebrow">Anomix</p>
        <h1>Fraud Control Center</h1>
        <div className="sidebar-card">
          <p>Behavioral monitoring</p>
          <strong>Admin v1</strong>
        </div>
      </aside>
      <main className="main-content">{children}</main>
    </div>
  );
}
