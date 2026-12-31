import React, { useState } from "react";
import { API_BASE_URL } from "../api/sessionsApi";
import {
  computeLiveElapsedSeconds,
  computeLiveRemainingSeconds,
  formatDurationSeconds,
} from "../utils/time";
import { AlertIcon, ArrowRightIcon, CheckIcon, CopyIcon } from "./Icons";

const DURATION_PRESETS = [25, 50, 90];

const SDK_SNIPPET = `from deepwork_sdk import ApiClient, PauseRequest, SessionCreate
from deepwork_sdk.api.sessions_api import SessionsApi

with ApiClient() as client:
    api = SessionsApi(client)
    session = api.create_session(
        SessionCreate(title="System design", duration=50)
    )
    api.start_session(session.id)
    api.pause_session(session.id, PauseRequest(reason="Team sync"))
    api.resume_session(session.id)
    done = api.complete_session(session.id)
    history = api.get_session_history()
    print(done.status, history.summary.completion_ratio)`;

const CONTRACT_SNIPPET = `POST   /sessions/                 201 -> Session (scheduled)
PATCH  /sessions/{id}/start       200 -> Session (active)
PATCH  /sessions/{id}/pause       200 -> paused (1-3) | interrupted (4th)
PATCH  /sessions/{id}/resume      200 -> active | 409 (abandoned)
PATCH  /sessions/{id}/complete    200 -> completed (<= +10%) | overdue
GET    /sessions/history          200 -> items + terminal summary`;

export default function LandingPage({
  openSessions,
  activeSession,
  summary,
  nowMs,
  loading,
  serviceUnavailable,
  onLaunchTracker,
  onQuickSchedule,
}) {
  const [title, setTitle] = useState("");
  const [duration, setDuration] = useState("50");
  const [submitting, setSubmitting] = useState(false);
  const [fieldErrors, setFieldErrors] = useState({});
  const [formError, setFormError] = useState("");
  const [codeTab, setCodeTab] = useState("sdk");
  const [copied, setCopied] = useState(false);

  const docsUrl = `${API_BASE_URL || ""}/docs`;
  const completionPct = Math.round((summary?.completion_ratio ?? 0) * 100);
  const totalClosed = summary?.total ?? 0;
  const queuedNext = openSessions.find((s) => s.status === "scheduled");
  const pausedSession = openSessions.find((s) => s.status === "paused");
  const consoleSession = activeSession || pausedSession || queuedNext || null;

  const numericDuration = Number(duration);

  async function handleQuickSubmit(event) {
    event.preventDefault();
    setFieldErrors({});
    setFormError("");

    const trimmedDuration = duration.trim();
    const parsedDuration = Number(trimmedDuration);
    const localErrors = {};
    if (!title.trim()) {
      localErrors.title = "Enter a short session title.";
    }
    if (
      !trimmedDuration ||
      !Number.isInteger(parsedDuration) ||
      parsedDuration <= 0
    ) {
      localErrors.duration = "Duration must be a positive whole number.";
    }
    if (Object.keys(localErrors).length > 0) {
      setFieldErrors(localErrors);
      return;
    }

    setSubmitting(true);
    try {
      await onQuickSchedule({
        title: title.trim(),
        goal: "",
        duration: parsedDuration,
      });
    } catch (normalizedError) {
      if (normalizedError.kind === "validation") {
        setFieldErrors(normalizedError.fieldErrors || {});
        setFormError(normalizedError.message);
      } else {
        setFormError(
          normalizedError.message || "Could not schedule session."
        );
      }
    } finally {
      setSubmitting(false);
    }
  }

  async function handleCopySnippet() {
    const text = codeTab === "sdk" ? SDK_SNIPPET : CONTRACT_SNIPPET;
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  }

  const activeRemaining = activeSession
    ? computeLiveRemainingSeconds(activeSession, nowMs)
    : null;
  const activeElapsed = activeSession
    ? computeLiveElapsedSeconds(activeSession, nowMs)
    : 0;
  const activeGraceTotal = activeSession
    ? activeSession.scheduled_duration * 66
    : 1;
  const activeProgressPct = activeSession
    ? Math.min(100, Math.max(0, (activeElapsed / activeGraceTotal) * 100))
    : 0;

  return (
    <main className="landing-main">
      <section className="landing-hero" aria-labelledby="landing-hero-title">
        <div className="hero-copy">
          <h1 id="landing-hero-title" className="hero-title">
            Focus tracking that <span className="hero-accent">enforces</span>{" "}
            your plan.
          </h1>
          <p className="hero-lead">
            Schedule timed deep-work blocks, log every interruption reason, and
            hold sessions to strict server-side rules: three resumable pauses, a
            10% completion deadline, and automatic abandonment recovery.
          </p>

          <div className="hero-cta-row">
            <button
              id="hero-launch-cta"
              type="button"
              className="btn btn-primary"
              onClick={onLaunchTracker}
            >
              <span>Launch Session Tracker</span>
              <ArrowRightIcon />
            </button>
            <a
              className="btn btn-secondary"
              href={docsUrl}
              target="_blank"
              rel="noreferrer"
            >
              Inspect API Docs
            </a>
          </div>

          <dl className="hero-proof-strip" aria-label="Core lifecycle limits">
            <div className="proof-cell">
              <dt>Pause ceiling</dt>
              <dd className="mono">3 max</dd>
              <span className="proof-note">4th pause marks interrupted</span>
            </div>
            <div className="proof-cell">
              <dt>Grace window</dt>
              <dd className="mono">+10%</dd>
              <span className="proof-note">Late finish marks overdue</span>
            </div>
            <div className="proof-cell">
              <dt>API &amp; SDK</dt>
              <dd className="mono">6 ops</dd>
              <span className="proof-note">OpenAPI + deepwork_sdk</span>
            </div>
          </dl>
        </div>

        <div className="panel hero-console" aria-labelledby="console-heading">
          <div className="panel-header">
            <h2 id="console-heading">Quick-Start Focus Console</h2>
            <span className="badge badge-scheduled">
              {serviceUnavailable
                ? "OFFLINE"
                : loading
                  ? "SYNCING"
                  : `${completionPct}% RATE · ${totalClosed} CLOSED`}
            </span>
          </div>

          <div className="console-telemetry">
            {activeSession ? (
              <>
                <div className="console-session-head">
                  <span className="console-session-title">
                    {activeSession.title}
                  </span>
                  <span className="badge badge-active">ACTIVE</span>
                </div>
                <div className="console-clock-row">
                  <span className="mono console-clock">
                    {activeRemaining !== null && activeRemaining > 0
                      ? formatDurationSeconds(activeRemaining)
                      : `+${formatDurationSeconds(
                          Math.abs(activeRemaining || 0)
                        )}`}
                  </span>
                  <span className="panel-meta mono">
                    {activeSession.pause_count} / 3 pauses ·{" "}
                    {activeSession.scheduled_duration}m plan
                  </span>
                </div>
                <div className="horizon-track" aria-hidden="true">
                  <div
                    className="horizon-fill horizon-fill-active"
                    style={{ width: `${activeProgressPct}%` }}
                  />
                  <div
                    className="horizon-grace-marker"
                    style={{ left: "90.91%" }}
                  />
                </div>
              </>
            ) : consoleSession ? (
              <>
                <div className="console-session-head">
                  <span className="console-session-title">
                    {consoleSession.title}
                  </span>
                  <span className={`badge badge-${consoleSession.status}`}>
                    {consoleSession.status}
                  </span>
                </div>
                <p className="console-submeta">
                  <span className="mono">
                    {consoleSession.scheduled_duration}m
                  </span>{" "}
                  block ready in your queue ·{" "}
                  <button
                    type="button"
                    className="inline-link-btn"
                    onClick={onLaunchTracker}
                  >
                    Open in Tracker
                  </button>
                </p>
              </>
            ) : (
              <p className="console-submeta">
                {serviceUnavailable
                  ? "Backend API unavailable — start the FastAPI server to schedule live blocks."
                  : "Queue is clear. Schedule a block below to jump straight into the focus bench."}
              </p>
            )}
          </div>

          <form
            className="schedule-form"
            onSubmit={handleQuickSubmit}
            noValidate
          >
            <div className="field">
              <label htmlFor="quick-title">
                Quick Schedule <span className="req-mark">*</span>
              </label>
              <input
                id="quick-title"
                name="title"
                type="text"
                placeholder="e.g., Ship API integration tests"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                disabled={submitting}
                aria-invalid={Boolean(fieldErrors.title)}
              />
              {fieldErrors.title && (
                <p className="field-error" role="alert">
                  {fieldErrors.title}
                </p>
              )}
            </div>

            <div className="field">
              <div className="field-label-row">
                <label htmlFor="quick-duration">
                  Duration (minutes) <span className="req-mark">*</span>
                </label>
                <div
                  className="preset-group"
                  role="group"
                  aria-label="Quick duration presets"
                >
                  {DURATION_PRESETS.map((preset) => (
                    <button
                      key={preset}
                      type="button"
                      className={`preset-chip ${
                        numericDuration === preset ? "preset-chip-active" : ""
                      }`}
                      onClick={() => setDuration(String(preset))}
                      disabled={submitting}
                    >
                      {preset}m
                    </button>
                  ))}
                </div>
              </div>
              <div className="quick-submit-row">
                <input
                  id="quick-duration"
                  name="duration"
                  type="number"
                  min="1"
                  step="1"
                  className="input-mono quick-duration-input"
                  value={duration}
                  onChange={(e) => setDuration(e.target.value)}
                  disabled={submitting}
                  aria-invalid={Boolean(fieldErrors.duration)}
                />
                <button
                  type="submit"
                  className="btn btn-primary quick-submit-btn"
                  disabled={submitting}
                >
                  {submitting ? "Scheduling..." : "Schedule & Open"}
                </button>
              </div>
              {fieldErrors.duration && (
                <p className="field-error" role="alert">
                  {fieldErrors.duration}
                </p>
              )}
            </div>

            {formError && (
              <p className="inline-alert" role="alert">
                <AlertIcon />
                <span>{formError}</span>
              </p>
            )}
          </form>
        </div>
      </section>

      <section id="rules" className="landing-section rules-showcase" aria-labelledby="rules-heading">
        <div className="rules-intro">
          <h2 id="rules-heading">Server-enforced deep work rules</h2>
          <p>
            Every state transition runs inside a serialized database
            transaction — never client-side timer math alone.
          </p>
          <p className="rules-flow mono">
            scheduled -&gt; active &lt;-&gt; paused (1–3) -&gt; completed / overdue / interrupted / abandoned
          </p>
        </div>

        <div className="rules-spec-list">
          <article className="rule-row">
            <div className="rule-head">
              <h3>Bounded interruption tracking</h3>
              <span className="rule-token mono">MAX 3 PAUSES</span>
            </div>
            <p>
              Sessions can pause only while active, and every pause requires a
              nonblank reason. Pauses 1–3 stay resumable; the 4th immediately
              closes the session as interrupted.
            </p>
            <code className="rule-trace mono">
              active -&gt; pause #4 -&gt; interrupted
            </code>
          </article>

          <article className="rule-row">
            <div className="rule-head">
              <h3>Strict 10% grace deadline</h3>
              <span className="rule-token mono">+10% GRACE</span>
            </div>
            <p>
              Finish at or before 55:00 on a 50-minute block to earn completed.
              Finish even one second past the grace window and it records as
              overdue, under manual user completion.
            </p>
            <code className="rule-trace mono">
              complete &gt; 1.10x -&gt; overdue
            </code>
          </article>

          <article className="rule-row">
            <div className="rule-head">
              <h3>Automatic pause abandonment</h3>
              <span className="rule-token mono">1X TIMEOUT</span>
            </div>
            <p>
              Leave a paused session unresumed for one full planned duration and
              any command, history read, or server restart reconciles it to
              abandoned with HTTP 409 conflict recovery.
            </p>
            <code className="rule-trace mono">
              resume &gt;= abandon_at -&gt; 409 abandoned
            </code>
          </article>
        </div>
      </section>

      <section id="sdk" className="landing-section sdk-split" aria-labelledby="sdk-heading">
        <div className="sdk-copy">
          <h2 id="sdk-heading">OpenAPI contract &amp; generated Python SDK</h2>
          <p>
            FastAPI publishes the OpenAPI 3.1 contract consumed directly by the
            React + Axios UI and the OpenAPI Generator Python client
            (<code>deepwork_sdk</code>).
          </p>
          <ul className="sdk-bullets">
            <li>
              Serialized write locking (<code>BEGIN IMMEDIATE</code> /{" "}
              <code>FOR UPDATE</code>)
            </li>
            <li>Structured 404, 409, 422, 503, and 500 error envelopes</li>
            <li>Terminal-only summary metrics and completion rate</li>
          </ul>
          <div className="sdk-cta-row">
            <button
              type="button"
              className="btn btn-primary"
              onClick={onLaunchTracker}
            >
              Open Live Workbench
            </button>
          </div>
        </div>

        <div className="code-console">
          <div className="code-console-bar">
            <div className="code-tabs" role="tablist" aria-label="Developer examples">
              <button
                type="button"
                role="tab"
                aria-selected={codeTab === "sdk"}
                className={`code-tab ${codeTab === "sdk" ? "code-tab-active" : ""}`}
                onClick={() => setCodeTab("sdk")}
              >
                Python SDK
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={codeTab === "http"}
                className={`code-tab ${codeTab === "http" ? "code-tab-active" : ""}`}
                onClick={() => setCodeTab("http")}
              >
                HTTP Contract
              </button>
            </div>
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              onClick={handleCopySnippet}
            >
              {copied ? <CheckIcon /> : <CopyIcon />}
              <span>{copied ? "Copied" : "Copy"}</span>
            </button>
          </div>
          <pre className="code-pre mono">
            <code>{codeTab === "sdk" ? SDK_SNIPPET : CONTRACT_SNIPPET}</code>
          </pre>
        </div>
      </section>

      <section className="closing-cta" aria-labelledby="closing-heading">
        <div>
          <h2 id="closing-heading">Ready for your next focused block?</h2>
          <p className="panel-subcopy">
            Open the tracker workbench to start queued sessions, monitor live
            grace windows, and review outcome statistics.
          </p>
        </div>
        <div className="closing-actions">
          <button
            type="button"
            className="btn btn-primary"
            onClick={onLaunchTracker}
          >
            <span>Open Session Tracker</span>
            <ArrowRightIcon />
          </button>
          <a
            className="btn btn-ghost"
            href={docsUrl}
            target="_blank"
            rel="noreferrer"
          >
            Swagger UI
          </a>
        </div>
      </section>
    </main>
  );
}
