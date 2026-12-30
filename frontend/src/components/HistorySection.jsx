import React from "react";
import { formatDurationSeconds, formatTimestamp } from "../utils/time";

export default function HistorySection({ sessions, summary }) {
  const totalClosed = summary?.total ?? 0;
  const completedCount = summary?.completed ?? 0;
  const overdueCount = summary?.overdue ?? 0;
  const interruptedCount = summary?.interrupted ?? 0;
  const abandonedCount = summary?.abandoned ?? 0;
  const completionPct = Math.round((summary?.completion_ratio ?? 0) * 100);

  const outcomeBars = [
    {
      key: "completed",
      label: "Completed On Time",
      count: completedCount,
      className: "bar-completed",
    },
    {
      key: "overdue",
      label: "Completed Late",
      count: overdueCount,
      className: "bar-overdue",
    },
    {
      key: "interrupted",
      label: "Interrupted",
      count: interruptedCount,
      className: "bar-interrupted",
    },
    {
      key: "abandoned",
      label: "Abandoned",
      count: abandonedCount,
      className: "bar-abandoned",
    },
  ];
  const maxOutcomeCount = Math.max(
    1,
    completedCount,
    overdueCount,
    interruptedCount,
    abandonedCount
  );

  return (
    <section className="card" aria-labelledby="history-heading">
      <div className="section-header">
        <h2 id="history-heading">History & Productivity Stats</h2>
        <span className="muted-note">
          Terminal outcomes only in summary metrics
        </span>
      </div>

      <div className="stats-grid" aria-label="Session summary statistics">
        <div className="stat-box">
          <span className="stat-label">Total Closed Sessions</span>
          <strong className="stat-value">{totalClosed}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Completion Rate</span>
          <strong className="stat-value">{completionPct}%</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Completed On Time</span>
          <strong className="stat-value">{completedCount}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Completed Late</span>
          <strong className="stat-value">{overdueCount}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Interrupted</span>
          <strong className="stat-value">{interruptedCount}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Abandoned</span>
          <strong className="stat-value">{abandonedCount}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Total Pauses</span>
          <strong className="stat-value">{summary?.total_pauses ?? 0}</strong>
        </div>
      </div>

      <p className="rate-explanation">
        Completion rate counts on-time and late finishes among all closed
        sessions, including interrupted and abandoned sessions.
      </p>

      <div className="outcomes-chart" aria-label="Closed session outcomes chart">
        <div className="outcomes-chart-header">
          <h3>Closed Session Outcomes</h3>
          {totalClosed === 0 && (
            <span className="muted-note">No closed sessions recorded yet</span>
          )}
        </div>
        <div className="bar-chart-grid">
          {outcomeBars.map((item) => {
            const pctHeight =
              totalClosed === 0
                ? 0
                : Math.round((item.count / maxOutcomeCount) * 100);
            return (
              <div key={item.key} className="bar-column">
                <span className="bar-count">{item.count}</span>
                <div className="bar-track" aria-hidden="true">
                  <div
                    className={`bar-fill ${item.className}`}
                    style={{ height: `${pctHeight}%` }}
                  />
                </div>
                <span className="bar-label">{item.label}</span>
              </div>
            );
          })}
        </div>
      </div>

      {sessions.length === 0 ? (
        <p className="empty-state">
          No completed, overdue, interrupted, or abandoned sessions yet.
        </p>
      ) : (
        <div className="table-wrap">
          <table className="history-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Goal</th>
                <th>Planned</th>
                <th>Elapsed</th>
                <th>Pauses</th>
                <th>Status</th>
                <th>Ended</th>
              </tr>
            </thead>
            <tbody>
              {sessions.map((session) => (
                <tr key={session.id}>
                  <td>{session.title}</td>
                  <td>{session.goal || <span className="muted-note">—</span>}</td>
                  <td>{session.scheduled_duration} min</td>
                  <td>
                    {formatDurationSeconds(session.elapsed_seconds)}{" "}
                    <span className="muted-note">({session.elapsed_seconds}s)</span>
                  </td>
                  <td>{session.pause_count}</td>
                  <td>
                    <span className={`badge badge-${session.status}`}>
                      {session.status}
                    </span>
                  </td>
                  <td>{formatTimestamp(session.end_time)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
