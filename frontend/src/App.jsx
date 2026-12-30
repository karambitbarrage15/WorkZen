import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  API_BASE_URL,
  completeSession,
  createSession,
  getSessionHistory,
  normalizeApiError,
  pauseSession,
  resumeSession,
  startSession,
} from "./api/sessionsApi";
import HistorySection from "./components/HistorySection";
import {
  AlertIcon,
  ArrowRightIcon,
  BrandMark,
  RefreshIcon,
  TerrainBackground,
} from "./components/Icons";
import LandingPage from "./components/LandingPage";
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

function resolveRouteFromPath(pathname) {
  const normalized = pathname.replace(/\/+$/, "") || "/";
  if (normalized === "/app" || normalized === "/tracker") {
    return "tracker";
  }
  return "landing";
}

export default function App() {
  const [route, setRoute] = useState(() =>
    typeof window !== "undefined"
      ? resolveRouteFromPath(window.location.pathname)
      : "landing"
  );
  const [sessions, setSessions] = useState([]);
  const [summary, setSummary] = useState(EMPTY_SUMMARY);
  const [loading, setLoading] = useState(true);
  const [serviceUnavailable, setServiceUnavailable] = useState(false);
  const [banner, setBanner] = useState(null);
  const [pendingIds, setPendingIds] = useState({});
  const [nowMs, setNowMs] = useState(() => Date.now());

  const docsUrl = `${API_BASE_URL || ""}/docs`;
  const openApiUrl = `${API_BASE_URL || ""}/openapi.json`;

  const scrollToSection = useCallback((sectionId) => {
    if (typeof document === "undefined") {
      return;
    }
    window.requestAnimationFrame(() => {
      const target = document.getElementById(sectionId);
      if (target) {
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  }, []);

  const navigateTo = useCallback(
    (nextPath, hash = "") => {
      const targetRoute = resolveRouteFromPath(nextPath);
      const nextUrl = hash ? `${nextPath}${hash}` : nextPath;
      if (
        typeof window !== "undefined" &&
        window.location.pathname + window.location.hash !== nextUrl
      ) {
        window.history.pushState({}, "", nextUrl);
      }
      setRoute(targetRoute);
      if (hash) {
        scrollToSection(hash.slice(1));
      } else if (typeof window !== "undefined") {
        window.scrollTo({ top: 0, behavior: "auto" });
      }
    },
    [scrollToSection]
  );

  useEffect(() => {
    const handlePopState = () => {
      setRoute(resolveRouteFromPath(window.location.pathname));
      if (window.location.hash) {
        scrollToSection(window.location.hash.slice(1));
      }
    };
    window.addEventListener("popstate", handlePopState);
    if (
      resolveRouteFromPath(window.location.pathname) === "landing" &&
      window.location.hash
    ) {
      scrollToSection(window.location.hash.slice(1));
    }
    return () => window.removeEventListener("popstate", handlePopState);
  }, [scrollToSection]);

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

  const activeSession = useMemo(
    () => openSessions.find((item) => item.status === "active"),
    [openSessions]
  );
  const hasActiveSession = Boolean(activeSession);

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
      return created;
    } catch (error) {
      const normalized = normalizeApiError(error);
      if (normalized.shouldReload) {
        await loadSessions({ silent: true });
      }
      throw normalized;
    }
  }

  async function handleQuickSchedule(payload) {
    const created = await handleCreate(payload);
    navigateTo("/app");
    return created;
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

  function handleNavClick(event, targetPath, hash = "") {
    if (
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey ||
      event.button !== 0
    ) {
      return;
    }
    event.preventDefault();
    navigateTo(targetPath, hash);
  }

  return (
    <div className="workspace-root">
      <TerrainBackground />
      <header className="topbar">
        <div className="topbar-inner">
          <div className="topbar-left">
            <a
              href="/"
              className="brand-lockup"
              onClick={(e) => handleNavClick(e, "/")}
            >
              <BrandMark size={18} />
              <span className="brand-name">Deep Work Session Tracker</span>
            </a>

            <nav className="topbar-nav" aria-label="Primary navigation">
              <a
                href="/"
                className={`nav-link ${route === "landing" ? "nav-link-active" : ""}`}
                onClick={(e) => handleNavClick(e, "/")}
                aria-current={route === "landing" ? "page" : undefined}
              >
                Overview
              </a>
              <a
                href="/#rules"
                className="nav-link"
                onClick={(e) => handleNavClick(e, "/", "#rules")}
              >
                Rules
              </a>
              <a
                href="/#sdk"
                className="nav-link"
                onClick={(e) => handleNavClick(e, "/", "#sdk")}
              >
                SDK
              </a>
              <a
                href={docsUrl}
                className="nav-link"
                target="_blank"
                rel="noreferrer"
              >
                API Docs
              </a>
              <a
                href="/app"
                className={`nav-link ${route === "tracker" ? "nav-link-active" : ""}`}
                onClick={(e) => handleNavClick(e, "/app")}
                aria-current={route === "tracker" ? "page" : undefined}
              >
                Tracker
              </a>
            </nav>
          </div>

          <div className="topbar-controls">
            <span
              className={`live-pill ${
                serviceUnavailable
                  ? "live-pill-offline"
                  : activeSession
                    ? "live-pill-active"
                    : "live-pill-idle"
              }`}
            >
              <span className="live-dot" aria-hidden="true" />
              <span>
                {serviceUnavailable
                  ? "API Offline"
                  : activeSession
                    ? "1 Active Session"
                    : `${openSessions.length} Open`}
              </span>
            </span>

            {route === "landing" ? (
              <button
                type="button"
                className="btn btn-primary btn-sm"
                onClick={() => navigateTo("/app")}
              >
                <span>Open Tracker</span>
                <ArrowRightIcon size={14} />
              </button>
            ) : (
              <button
                type="button"
                className="btn btn-ghost btn-sm"
                onClick={() => loadSessions()}
                disabled={loading}
              >
                <RefreshIcon spinning={loading} />
                <span>{loading ? "Refreshing..." : "Refresh"}</span>
              </button>
            )}
          </div>
        </div>
      </header>

      <div className="workspace-container">
        {banner && route === "tracker" && (
          <div
            className={`banner ${banner.type === "error" ? "banner-error" : "banner-info"}`}
            role="status"
          >
            <div className="banner-message">
              {banner.type === "error" && <AlertIcon />}
              <span>{banner.text}</span>
            </div>
            {serviceUnavailable && (
              <button
                type="button"
                className="btn btn-primary btn-sm"
                onClick={() => loadSessions()}
              >
                Retry Connection
              </button>
            )}
          </div>
        )}

        {route === "landing" ? (
          <LandingPage
            openSessions={openSessions}
            activeSession={activeSession}
            summary={summary}
            nowMs={nowMs}
            loading={loading}
            serviceUnavailable={serviceUnavailable}
            onLaunchTracker={() => navigateTo("/app")}
            onQuickSchedule={handleQuickSchedule}
          />
        ) : loading && sessions.length === 0 ? (
          <main className="loading-grid" aria-busy="true">
            <div className="panel skeleton-panel">
              <div className="skeleton-line skeleton-lg" />
              <div className="skeleton-line skeleton-md" />
              <div className="skeleton-line skeleton-sm" />
            </div>
            <div className="panel skeleton-panel">
              <div className="skeleton-line skeleton-md" />
              <div className="skeleton-line skeleton-sm" />
            </div>
          </main>
        ) : (
          <main className="workbench-layout">
            <div className="workbench-primary">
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
            </div>

            <aside className="workbench-rail">
              <ScheduleForm onCreate={handleCreate} disabled={loading} />
            </aside>

            <div className="workbench-telemetry">
              <HistorySection sessions={historySessions} summary={summary} />
            </div>
          </main>
        )}
      </div>

      <footer className="site-footer">
        <div className="footer-inner">
          <div className="footer-grid">
            <div className="footer-brand">
              <a
                href="/"
                className="brand-lockup"
                onClick={(e) => handleNavClick(e, "/")}
              >
                <BrandMark size={18} />
                <span className="brand-name">Deep Work Session Tracker</span>
              </a>
              <p className="footer-tagline">
                Server-enforced deep work session scheduler, interruption log,
                and completion telemetry backed by FastAPI and OpenAPI.
              </p>
              <p className="footer-status mono">
                {serviceUnavailable
                  ? "API OFFLINE · START FASTAPI SERVER"
                  : `LIVE API · ${summary?.total ?? 0} CLOSED · ${openSessions.length} OPEN`}
              </p>
            </div>

            <div className="footer-col">
              <h2 className="footer-heading">Product</h2>
              <ul className="footer-list">
                <li>
                  <a
                    href="/"
                    className="footer-link"
                    onClick={(e) => handleNavClick(e, "/")}
                  >
                    Overview
                  </a>
                </li>
                <li>
                  <a
                    href="/app"
                    className="footer-link"
                    onClick={(e) => handleNavClick(e, "/app")}
                  >
                    Session Tracker
                  </a>
                </li>
                <li>
                  <a
                    href="/#rules"
                    className="footer-link"
                    onClick={(e) => handleNavClick(e, "/", "#rules")}
                  >
                    Lifecycle Rules
                  </a>
                </li>
                <li>
                  <a
                    href="/#sdk"
                    className="footer-link"
                    onClick={(e) => handleNavClick(e, "/", "#sdk")}
                  >
                    Python SDK Guide
                  </a>
                </li>
              </ul>
            </div>

            <div className="footer-col">
              <h2 className="footer-heading">Developer API</h2>
              <ul className="footer-list">
                <li>
                  <a
                    href={docsUrl}
                    className="footer-link"
                    target="_blank"
                    rel="noreferrer"
                  >
                    Swagger UI (/docs)
                  </a>
                </li>
                <li>
                  <a
                    href={openApiUrl}
                    className="footer-link"
                    target="_blank"
                    rel="noreferrer"
                  >
                    OpenAPI 3.1 Schema
                  </a>
                </li>
                <li>
                  <a
                    href="https://github.com/karambitbarrage15/WorkZen"
                    className="footer-link"
                    target="_blank"
                    rel="noreferrer"
                  >
                    GitHub Repository
                  </a>
                </li>
              </ul>
            </div>

            <div className="footer-col">
              <h2 className="footer-heading">Engine Guardrails</h2>
              <ul className="footer-specs mono">
                <li>Pause cap: 3 max (4th interrupted)</li>
                <li>Grace limit: +10% (66 * M sec)</li>
                <li>Pause timeout: 1x planned abandon</li>
                <li>Endpoints: 6 REST /sessions ops</li>
              </ul>
            </div>
          </div>

          <div className="footer-bottom">
            <span>WorkZen · Deep Work Session Tracker</span>
            <span className="mono footer-stack">
              FastAPI · SQLAlchemy · React · deepwork_sdk
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
}
