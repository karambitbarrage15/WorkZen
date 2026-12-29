import React from "react";
import { formatDurationSeconds, formatTimestamp } from "../utils/time";

export default function HistorySection({ sessions, summary }) {
  const completionPct = Math.round((summary?.completion_ratio ?? 0) * 100);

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
          <span className="stat-label">Total Finished</span>
          <strong className="stat-value">{summary?.total ?? 0}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Completion Ratio</span>
          <strong className="stat-value">{completionPct}%</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Completed</span>
          <strong className="stat-value">{summary?.completed ?? 0}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Overdue</span>
          <strong className="stat-value">{summary?.overdue ?? 0}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Interrupted</span>
          <strong className="stat-value">{summary?.interrupted ?? 0}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Abandoned</span>
          <strong className="stat-value">{summary?.abandoned ?? 0}</strong>
        </div>
        <div className="stat-box">
          <span className="stat-label">Total Pauses</span>
          <strong className="stat-value">{summary?.total_pauses ?? 0}</strong>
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
