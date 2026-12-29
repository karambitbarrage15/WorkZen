import React, { useState } from "react";
import {
  computeLiveElapsedSeconds,
  computeLiveRemainingSeconds,
  formatDurationSeconds,
  formatTimestamp,
} from "../utils/time";

export default function OpenSessions({
  sessions,
  nowMs,
  pendingIds,
  onStart,
  onPause,
  onResume,
  onComplete,
}) {
  const [pausingSessionId, setPausingSessionId] = useState(null);
  const [reasonInput, setReasonInput] = useState("");
  const [reasonError, setReasonError] = useState("");

  function openPausePrompt(sessionId) {
    setPausingSessionId(sessionId);
    setReasonInput("");
    setReasonError("");
  }

  function cancelPausePrompt() {
    setPausingSessionId(null);
    setReasonInput("");
    setReasonError("");
  }

  async function submitPause(event, sessionId) {
    event.preventDefault();
    const trimmed = reasonInput.trim();
    if (!trimmed) {
      setReasonError("Please enter an interruption reason before pausing.");
      return;
    }
    setReasonError("");
    try {
      await onPause(sessionId, trimmed);
      cancelPausePrompt();
    } catch (normalizedError) {
      if (normalizedError.kind === "validation") {
        setReasonError(
          normalizedError.fieldErrors?.reason || normalizedError.message
        );
      } else {
        cancelPausePrompt();
      }
    }
  }

  return (
    <section className="card" aria-labelledby="open-sessions-heading">
      <div className="section-header">
        <h2 id="open-sessions-heading">Open Sessions ({sessions.length})</h2>
        <span className="muted-note">
          Scheduled, active, and paused sessions ready for action
        </span>
      </div>

      {sessions.length === 0 ? (
        <p className="empty-state">
          No open sessions. Schedule a new deep work block above to get started.
        </p>
      ) : (
        <div className="session-list">
          {sessions.map((session) => {
            const isBusy = Boolean(pendingIds[session.id]);
            const isActive = session.status === "active";
            const isPaused = session.status === "paused";
            const isScheduled = session.status === "scheduled";
            const remainingSeconds = isActive
              ? computeLiveRemainingSeconds(session, nowMs)
              : null;
            const liveElapsed = computeLiveElapsedSeconds(session, nowMs);
            const graceLimitSeconds = session.scheduled_duration * 66;
            const pastGrace = isActive && liveElapsed > graceLimitSeconds;

            return (
              <article
                key={session.id}
                className={`session-card session-${session.status}`}
              >
                <div className="session-card-top">
                  <div>
                    <div className="session-title-row">
                      <h3>{session.title}</h3>
                      <span className={`badge badge-${session.status}`}>
                        {session.status}
                      </span>
                    </div>
                    {session.goal && <p className="session-goal">{session.goal}</p>}
                  </div>
                  <div className="session-metrics">
                    <span>Planned: {session.scheduled_duration}m</span>
                    <span>Pauses: {session.pause_count} / 3 resumable</span>
                    <span>Elapsed: {formatDurationSeconds(liveElapsed)}</span>
                  </div>
                </div>

                {isActive && remainingSeconds !== null && (
                  <div
                    className={`countdown-bar ${
                      pastGrace
                        ? "countdown-overdue"
                        : remainingSeconds <= 0
                          ? "countdown-grace"
                          : ""
                    }`}
                  >
                    {remainingSeconds > 0 ? (
                      <span>
                        Time remaining:{" "}
                        <strong>{formatDurationSeconds(remainingSeconds)}</strong>
                      </span>
                    ) : pastGrace ? (
                      <span>
                        Past 10% grace deadline by{" "}
                        <strong>
                          {formatDurationSeconds(liveElapsed - graceLimitSeconds)}
                        </strong>{" "}
                        — complete manually when finished (will mark overdue).
                      </span>
                    ) : (
                      <span>
                        Planned duration reached (within 10% grace window) —{" "}
                        <strong>
                          {formatDurationSeconds(graceLimitSeconds - liveElapsed)}
                        </strong>{" "}
                        left before overdue.
                      </span>
                    )}
                  </div>
                )}

                {isPaused && session.abandon_at && (
                  <p className="abandon-note">
                    Abandonment timeout: <strong>{formatTimestamp(session.abandon_at)}</strong>{" "}
                    (resume before then or this session will be marked abandoned)
                  </p>
                )}

                <div className="session-meta-row">
                  <span>Created: {formatTimestamp(session.created_at)}</span>
                  {session.start_time && (
                    <span>Started: {formatTimestamp(session.start_time)}</span>
                  )}
                </div>

                <div className="session-actions">
                  {isScheduled && (
                    <button
                      type="button"
                      className="btn btn-primary"
                      disabled={isBusy}
                      onClick={() => onStart(session.id)}
                    >
                      {isBusy ? "Starting..." : "Start"}
                    </button>
                  )}

                  {isActive && (
                    <>
                      <button
                        type="button"
                        className="btn btn-secondary"
                        disabled={isBusy}
                        onClick={() => openPausePrompt(session.id)}
                      >
                        {session.pause_count >= 3
                          ? "Pause (4th — interrupts)"
                          : "Pause"}
                      </button>
                      <button
                        type="button"
                        className="btn btn-success"
                        disabled={isBusy}
                        onClick={() => onComplete(session.id)}
                      >
                        {isBusy ? "Completing..." : "Complete"}
                      </button>
                    </>
                  )}

                  {isPaused && (
                    <button
                      type="button"
                      className="btn btn-primary"
                      disabled={isBusy}
                      onClick={() => onResume(session.id)}
                    >
                      {isBusy ? "Resuming..." : "Resume"}
                    </button>
                  )}
                </div>

                {isActive && pausingSessionId === session.id && (
                  <form
                    className="pause-reason-form"
                    onSubmit={(e) => submitPause(e, session.id)}
                    noValidate
                  >
                    <label htmlFor={`pause-reason-${session.id}`}>
                      Interruption reason
                    </label>
                    <div className="pause-reason-row">
                      <input
                        id={`pause-reason-${session.id}`}
                        type="text"
                        placeholder="e.g., Urgent phone call"
                        value={reasonInput}
                        onChange={(e) => setReasonInput(e.target.value)}
                        disabled={isBusy}
                        autoFocus
                      />
                      <button
                        type="submit"
                        className="btn btn-secondary"
                        disabled={isBusy}
                      >
                        {isBusy ? "Saving..." : "Confirm Pause"}
                      </button>
                      <button
                        type="button"
                        className="btn btn-ghost"
                        disabled={isBusy}
                        onClick={cancelPausePrompt}
                      >
                        Cancel
                      </button>
                    </div>
                    {reasonError && (
                      <p className="field-error" role="alert">
                        {reasonError}
                      </p>
                    )}
                  </form>
                )}
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
