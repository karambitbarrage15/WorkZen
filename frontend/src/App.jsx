import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  completeSession,
  createSession,
  getSessionHistory,
  normalizeApiError,
  pauseSession,
  resumeSession,
  startSession,
} from "./api/sessionsApi";
import HistorySection from "./components/HistorySection";
import OpenSessions from "./components/OpenSessions";
import ScheduleForm from "./components/ScheduleForm";

const OPEN_STATUSES = new Set(["scheduled", "active", "paused"]);

const EMPTY_SUMMARY = {
  total: 0,
  completed: 0,
  overdue: 0,
  interrupted: 0,
  abandoned: 0,
  total_pauses: 0,
  completion_ratio: 0,
};

export default function App() {
  const [sessions, setSessions] = useState([]);
  const [summary, setSummary] = useState(EMPTY_SUMMARY);
  const [loading, setLoading] = useState(true);
  const [serviceUnavailable, setServiceUnavailable] = useState(false);
  const [banner, setBanner] = useState(null);
  const [pendingIds, setPendingIds] = useState({});
  const [nowMs, setNowMs] = useState(() => Date.now());

  const loadSessions = useCallback(async ({ silent = false } = {}) => {
    if (!silent) {
      setLoading(true);
    }
    try {
      const data = await getSessionHistory(true);
      setSessions(data.items || []);
      setSummary(data.summary || EMPTY_SUMMARY);
      setServiceUnavailable(false);
      return data;
    } catch (error) {
      const normalized = normalizeApiError(error);
      if (normalized.kind === "network") {
        setServiceUnavailable(true);
      }
      setBanner({ type: "error", text: normalized.message });
      return null;
    } finally {
      if (!silent) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    loadSessions();
  }, [loadSessions]);

  const openSessions = useMemo(
    () => sessions.filter((item) => OPEN_STATUSES.has(item.status)),
    [sessions]
  );

  const historySessions = useMemo(
    () => sessions.filter((item) => !OPEN_STATUSES.has(item.status)),
    [sessions]
  );

  const hasActiveSession = useMemo(
    () => openSessions.some((item) => item.status === "active"),
    [openSessions]
  );

  // Live 1-second timer tick while any session is active.
  useEffect(() => {
    if (!hasActiveSession) {
      return undefined;
    }
    setNowMs(Date.now());
    const intervalId = window.setInterval(() => {
      setNowMs(Date.now());
    }, 1000);
    return () => window.clearInterval(intervalId);
  }, [hasActiveSession]);

  // Recheck the server when the browser tab regains focus or visibility.
  useEffect(() => {
    const handleFocus = () => {
      loadSessions({ silent: true });
    };
    const handleVisibility = () => {
      if (document.visibilityState === "visible") {
        loadSessions({ silent: true });
      }
    };
    window.addEventListener("focus", handleFocus);
    document.addEventListener("visibilitychange", handleVisibility);
    return () => {
      window.removeEventListener("focus", handleFocus);
      document.removeEventListener("visibilitychange", handleVisibility);
    };
  }, [loadSessions]);

  // Schedule a recheck right when the earliest paused session reaches abandon_at.
  useEffect(() => {
    const abandonTimes = openSessions
      .filter((item) => item.status === "paused" && item.abandon_at)
      .map((item) => Date.parse(item.abandon_at))
      .filter((ts) => !Number.isNaN(ts));

    if (abandonTimes.length === 0) {
      return undefined;
    }

    const earliestMs = Math.min(...abandonTimes);
    const delayMs = Math.max(250, earliestMs - Date.now() + 250);
    const timerId = window.setTimeout(() => {
      loadSessions({ silent: true });
    }, delayMs);

    return () => window.clearTimeout(timerId);
  }, [openSessions, loadSessions]);

  function applySessionUpdate(updatedSession) {
    setSessions((prev) => {
      const exists = prev.some((item) => item.id === updatedSession.id);
      if (exists) {
        return prev.map((item) =>
          item.id === updatedSession.id ? updatedSession : item
        );
      }
      return [updatedSession, ...prev];
    });
  }

  async function handleCreate(payload) {
    try {
      const created = await createSession(payload);
      applySessionUpdate(created);
      setBanner({
        type: "info",
        text: `Scheduled "${created.title}" (${created.scheduled_duration} min).`,
      });
      await loadSessions({ silent: true });
    } catch (error) {
      const normalized = normalizeApiError(error);
      if (normalized.shouldReload) {
        await loadSessions({ silent: true });
      }
      throw normalized;
    }
  }

  async function runSessionMutation(sessionId, actionFn, successLabel) {
    setPendingIds((prev) => ({ ...prev, [sessionId]: true }));
    setBanner(null);
    try {
      const updated = await actionFn();
      applySessionUpdate(updated);
      setBanner({
        type: "info",
        text: `${successLabel}: "${updated.title}" is now ${updated.status}.`,
      });
      await loadSessions({ silent: true });
      return updated;
    } catch (error) {
      const normalized = normalizeApiError(error);
      setBanner({ type: "error", text: normalized.message });
      if (normalized.shouldReload) {
        await loadSessions({ silent: true });
      }
      throw normalized;
    } finally {
      setPendingIds((prev) => {
        const next = { ...prev };
        delete next[sessionId];
        return next;
      });
    }
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <h1>Deep Work Session Tracker</h1>
          <p className="subtitle">
            Plan focused blocks, track interruptions, and review completion ratios.
          </p>
        </div>
        <button
          type="button"
          className="btn btn-ghost"
          onClick={() => loadSessions()}
          disabled={loading}
        >
          {loading ? "Refreshing..." : "Refresh"}
        </button>
      </header>

      {banner && (
        <div
          className={`banner ${banner.type === "error" ? "banner-error" : "banner-info"}`}
          role="status"
        >
          <span>{banner.text}</span>
          {serviceUnavailable && (
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => loadSessions()}
            >
              Retry Connection
            </button>
          )}
        </div>
      )}

      <main className="main-stack">
        <ScheduleForm onCreate={handleCreate} disabled={loading} />

        {loading && sessions.length === 0 ? (
          <section className="card">
            <p className="empty-state">Loading sessions from API...</p>
          </section>
        ) : (
          <>
            <OpenSessions
              sessions={openSessions}
              nowMs={nowMs}
              pendingIds={pendingIds}
              onStart={(id) =>
                runSessionMutation(id, () => startSession(id), "Started")
              }
              onPause={(id, reason) =>
                runSessionMutation(
                  id,
                  () => pauseSession(id, reason),
                  "Paused"
                )
              }
              onResume={(id) =>
                runSessionMutation(id, () => resumeSession(id), "Resumed")
              }
              onComplete={(id) =>
                runSessionMutation(id, () => completeSession(id), "Completed")
              }
            />

            <HistorySection sessions={historySessions} summary={summary} />
          </>
        )}
      </main>
    </div>
  );
}
