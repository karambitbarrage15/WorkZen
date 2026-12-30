import React, { useMemo, useState } from "react";
import { formatDurationSeconds, formatTimestamp } from "../utils/time";

const STATUS_FILTERS = [
  { key: "all", label: "All" },
  { key: "completed", label: "Completed On Time" },
  { key: "overdue", label: "Completed Late" },
  { key: "interrupted", label: "Interrupted" },
  { key: "abandoned", label: "Abandoned" },
];

export default function HistorySection({ sessions, summary }) {
  const [statusFilter, setStatusFilter] = useState("all");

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

  const filteredSessions = useMemo(() => {
    if (statusFilter === "all") {
      return sessions;
    }
    return sessions.filter((s) => s.status === statusFilter);
  }, [sessions, statusFilter]);

  return (
    <>
      <section className="panel telemetry-panel" aria-labelledby="stats-heading">
        <div className="panel-header">
          <h2 id="stats-heading">Productivity Summary</h2>
          <span className="panel-meta">Closed sessions only</span>
        </div>

        <dl className="stats-ledger" aria-label="Session summary statistics">
          <div className="stat-cell stat-cell-rate">
            <dt>Completion Rate</dt>
            <dd className="mono stat-rate-num">{completionPct}%</dd>
          </div>
          <div className="stat-cell">
            <dt>Total Closed Sessions</dt>
            <dd className="mono">{totalClosed}</dd>
          </div>
          <div className="stat-cell">
            <dt>Completed On Time</dt>
            <dd className="mono text-cyan">{completedCount}</dd>
          </div>
          <div className="stat-cell">
            <dt>Completed Late</dt>
            <dd className="mono text-amber">{overdueCount}</dd>
          </div>
          <div className="stat-cell">
            <dt>Interrupted</dt>
            <dd className="mono text-crimson">{interruptedCount}</dd>
          </div>
          <div className="stat-cell">
            <dt>Abandoned</dt>
            <dd className="mono text-muted">{abandonedCount}</dd>
          </div>
          <div className="stat-cell">
            <dt>Total Pauses</dt>
            <dd className="mono">{summary?.total_pauses ?? 0}</dd>
          </div>
        </dl>

        <p className="rate-explanation">
          Completion rate counts on-time and late finishes among all closed
          sessions, including interrupted and abandoned sessions.
        </p>

        <div className="outcomes-chart" aria-label="Closed session outcomes chart">
          <div className="outcomes-chart-header">
            <h3>Closed Session Outcomes</h3>
            {totalClosed === 0 && (
              <span className="panel-meta">No closed sessions recorded yet</span>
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
                  <span className="bar-count mono">{item.count}</span>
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
      </section>

      <section className="panel history-panel" aria-labelledby="history-heading">
        <div className="panel-header">
          <div>
            <h2 id="history-heading">History & Session Ledger</h2>
            <p className="panel-subcopy">
              Newest closed sessions first with recorded wall-clock durations and pause counts.
            </p>
          </div>
          {sessions.length > 0 && (
            <div className="filter-pills" role="group" aria-label="Filter closed sessions">
              {STATUS_FILTERS.map((opt) => (
                <button
                  key={opt.key}
                  type="button"
                  className={`filter-pill ${
                    statusFilter === opt.key ? "filter-pill-active" : ""
                  }`}
                  onClick={() => setStatusFilter(opt.key)}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          )}
        </div>

        {sessions.length === 0 ? (
          <p className="empty-copy">
            No completed, overdue, interrupted, or abandoned sessions yet.
          </p>
        ) : filteredSessions.length === 0 ? (
          <p className="empty-copy">
            No closed sessions match the selected outcome filter.
          </p>
        ) : (
          <div className="table-wrap">
            <table className="history-table">
              <thead>
                <tr>
                  <th>Session</th>
                  <th>Goal</th>
                  <th>Planned</th>
                  <th>Elapsed</th>
                  <th>Pauses</th>
                  <th>Outcome</th>
                  <th>Ended</th>
                </tr>
              </thead>
              <tbody>
                {filteredSessions.map((session) => (
                  <tr key={session.id}>
                    <td className="cell-title" data-label="Session">
                      {session.title}
                    </td>
                    <td className="cell-goal" data-label="Goal">
                      {session.goal || <span className="cell-dash">—</span>}
                    </td>
                    <td className="mono" data-label="Planned">
                      {session.scheduled_duration}m
                    </td>
                    <td className="mono" data-label="Elapsed">
                      <span>
                        {formatDurationSeconds(session.elapsed_seconds)}{" "}
                        <span className="cell-submono">
                          ({session.elapsed_seconds}s)
                        </span>
                      </span>
                    </td>
                    <td className="mono" data-label="Pauses">
                      {session.pause_count}
                    </td>
                    <td data-label="Outcome">
                      <span className={`badge badge-${session.status}`}>
                        {session.status}
                      </span>
                    </td>
                    <td className="mono cell-ts" data-label="Ended">
                      {formatTimestamp(session.end_time)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}
