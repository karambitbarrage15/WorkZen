export function formatDurationSeconds(totalSeconds) {
  const safeSeconds = Math.max(0, Math.floor(totalSeconds || 0));
  const hours = Math.floor(safeSeconds / 3600);
  const minutes = Math.floor((safeSeconds % 3600) / 60);
  const seconds = safeSeconds % 60;
  const pad = (value) => String(value).padStart(2, "0");
  if (hours > 0) {
    return `${hours}:${pad(minutes)}:${pad(seconds)}`;
  }
  return `${pad(minutes)}:${pad(seconds)}`;
}

export function formatTimestamp(isoString) {
  if (!isoString) {
    return "—";
  }
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) {
    return isoString;
  }
  return date.toLocaleString([], {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

export function computeLiveRemainingSeconds(session, nowMs) {
  if (!session.start_time) {
    return session.scheduled_duration * 60;
  }
  const startMs = Date.parse(session.start_time);
  const elapsedSeconds = Math.max(0, Math.floor((nowMs - startMs) / 1000));
  return session.scheduled_duration * 60 - elapsedSeconds;
}

export function computeLiveElapsedSeconds(session, nowMs) {
  if (session.status === "scheduled" || !session.start_time) {
    return 0;
  }
  if (session.end_time || session.status !== "active") {
    return session.elapsed_seconds;
  }
  const startMs = Date.parse(session.start_time);
  return Math.max(0, Math.floor((nowMs - startMs) / 1000));
}
