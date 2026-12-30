import React, { useState } from "react";
import {
  computeLiveElapsedSeconds,
  computeLiveRemainingSeconds,
  formatDurationSeconds,
  formatTimestamp,
} from "../utils/time";
import { AlertIcon, CheckIcon, PauseIcon, PlayIcon } from "./Icons";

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

  const runningSessions = sessions.filter(
    (s) => s.status === "active" || s.status === "paused"
  );
  const queuedSessions = sessions.filter((s) => s.status === "scheduled");

  function renderSessionBlock(session, { isFocal }) {
    const isBusy = Boolean(pendingIds[session.id]);
    const isActive = session.status === "active";
    const isPaused = session.status === "paused";
    const isScheduled = session.status === "scheduled";
    const remainingSeconds = isActive
      ? computeLiveRemainingSeconds(session, nowMs)
      : null;
    const liveElapsed = computeLiveElapsedSeconds(session, nowMs);
    const plannedSeconds = session.scheduled_duration * 60;
    const graceLimitSeconds = session.scheduled_duration * 66;
    const pastGrace = isActive && liveElapsed > graceLimitSeconds;

    // Horizon rail math: scale bar to 100% = graceLimitSeconds, marking the 100% planned split at ~90.91%.
    const plannedSplitPct = (plannedSeconds / graceLimitSeconds) * 100;
    const fillPct = Math.min(100, Math.max(0, (liveElapsed / graceLimitSeconds) * 100));

    return (
      <article
        key={session.id}
        className={`session-row ${isFocal ? "session-row-focal" : "session-row-queued"}`}
      >
        <div className="session-row-head">
          <div className="session-heading-group">
            <div className="session-title-row">
              <h3>{session.title}</h3>
              <span className={`badge badge-${session.status}`}>
                {session.status}
              </span>
            </div>
            {session.goal && <p className="session-goal">{session.goal}</p>}
          </div>

          <dl className="session-kv">
            <div>
              <dt>Planned</dt>
              <dd className="mono">{session.scheduled_duration}m</dd>
            </div>
            <div>
              <dt>Pauses</dt>
              <dd className="mono">{session.pause_count} / 3</dd>
            </div>
            <div>
              <dt>Elapsed</dt>
              <dd className="mono">{formatDurationSeconds(liveElapsed)}</dd>
            </div>
          </dl>
        </div>

        {isActive && remainingSeconds !== null && (
          <div className="telemetry-block">
            <div className="telemetry-readout">
              <div className="countdown-display">
                {remainingSeconds > 0 ? (
                  <>
                    <span className="countdown-label">Time remaining:</span>
                    <strong className="countdown-clock mono">
                      {formatDurationSeconds(remainingSeconds)}
                    </strong>
                  </>
                ) : pastGrace ? (
                  <span className="countdown-alert-text">
                    Past 10% grace deadline by{" "}
                    <strong className="mono">
                      {formatDurationSeconds(liveElapsed - graceLimitSeconds)}
                    </strong>{" "}
                    — complete manually when finished (marks overdue).
                  </span>
                ) : (
                  <span className="countdown-grace-text">
                    Planned duration reached (in 10% grace window) —{" "}
                    <strong className="mono">
                      {formatDurationSeconds(graceLimitSeconds - liveElapsed)}
                    </strong>{" "}
                    left before overdue.
                  </span>
                )}
              </div>
              <span className="mono grace-caption">
                Grace cap {formatDurationSeconds(graceLimitSeconds)}
              </span>
            </div>

            <div className="horizon-track" aria-hidden="true">
              <div
                className={`horizon-fill ${
                  pastGrace
                    ? "horizon-fill-overdue"
                    : remainingSeconds <= 0
                      ? "horizon-fill-grace"
                      : "horizon-fill-active"
                }`}
                style={{ width: `${fillPct}%` }}
              />
              <div
                className="horizon-grace-marker"
                style={{ left: `${plannedSplitPct}%` }}
              />
            </div>
          </div>
        )}

        {isPaused && session.abandon_at && (
          <div className="pause-notice">
            <AlertIcon />
            <span>
              Abandonment timeout:{" "}
              <strong className="mono">{formatTimestamp(session.abandon_at)}</strong>{" "}
              — resume before expiry or this session closes as abandoned.
            </span>
          </div>
        )}

        <div className="session-foot">
          <div className="session-timestamps mono">
            <span>Created {formatTimestamp(session.created_at)}</span>
            {session.start_time && (
              <span>Started {formatTimestamp(session.start_time)}</span>
            )}
          </div>

          <div className="session-actions">
            {isScheduled && (
              <button
                type="button"
                className="btn btn-primary btn-sm"
                disabled={isBusy}
                onClick={() => onStart(session.id)}
              >
                <PlayIcon />
                <span>{isBusy ? "Starting..." : "Start"}</span>
              </button>
            )}

            {isActive && (
              <>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={isBusy}
                  onClick={() => openPausePrompt(session.id)}
                >
                  <PauseIcon />
                  <span>
                    {session.pause_count >= 3
                      ? "Pause (4th — interrupts)"
                      : "Pause"}
                  </span>
                </button>
                <button
                  type="button"
                  className="btn btn-success btn-sm"
                  disabled={isBusy}
                  onClick={() => onComplete(session.id)}
                >
                  <CheckIcon />
                  <span>{isBusy ? "Completing..." : "Complete"}</span>
                </button>
              </>
            )}

            {isPaused && (
              <button
                type="button"
                className="btn btn-primary btn-sm"
                disabled={isBusy}
                onClick={() => onResume(session.id)}
              >
                <PlayIcon />
                <span>{isBusy ? "Resuming..." : "Resume"}</span>
              </button>
            )}
          </div>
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
                placeholder="e.g., Urgent production check"
                value={reasonInput}
                onChange={(e) => setReasonInput(e.target.value)}
                disabled={isBusy}
                autoFocus
              />
              <button
                type="submit"
                className="btn btn-primary btn-sm"
                disabled={isBusy}
              >
                {isBusy ? "Saving..." : "Confirm Pause"}
              </button>
              <button
                type="button"
                className="btn btn-ghost btn-sm"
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
  }

  return (
    <section className="panel focus-bench" aria-labelledby="open-sessions-heading">
      <div className="panel-header">
        <h2 id="open-sessions-heading">Open Sessions ({sessions.length})</h2>
        <span className="panel-meta">
          Active, paused, and scheduled blocks
        </span>
      </div>

      {sessions.length === 0 ? (
        <div className="empty-bench">
          <p className="empty-title">No active or scheduled sessions</p>
          <p className="empty-copy">
            Use the scheduler on the right to queue a deep-work block, then start
            it when you are ready to lock in.
          </p>
        </div>
      ) : (
        <div className="bench-stack">
          {runningSessions.length > 0 && (
            <div className="focal-group">
              {runningSessions.map((session) =>
                renderSessionBlock(session, { isFocal: true })
              )}
            </div>
          )}

          {queuedSessions.length > 0 && (
            <div className="queue-group">
              {runningSessions.length > 0 && (
                <div className="group-divider">
                  <span>Queued ({queuedSessions.length})</span>
                </div>
              )}
              {queuedSessions.map((session) =>
                renderSessionBlock(session, { isFocal: false })
              )}
            </div>
          )}
        </div>
      )}
    </section>
  );
}
