import axios from "axios";

const isLocalhost =
  typeof window !== "undefined" &&
  (window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1");

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  (isLocalhost ? "http://localhost:8000" : "");

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
  timeout: 10000,
});

/**
 * Separate transport/network failures, FastAPI 422 field errors, and domain 4xx/5xx responses.
 */
export function normalizeApiError(error) {
  if (!error.response) {
    const targetOrigin =
      API_BASE_URL ||
      (typeof window !== "undefined" ? window.location.origin : "the API");
    return {
      kind: "network",
      statusCode: null,
      code: "service_unavailable",
      message:
        "Unable to reach the Deep Work API server. Verify the backend is running on " +
        targetOrigin +
        ".",
      fieldErrors: {},
      shouldReload: true,
    };
  }

  const { status, data } = error.response;

  if (status === 422) {
    const fieldErrors = {};
    const items = Array.isArray(data?.detail) ? data.detail : [];
    for (const item of items) {
      const loc = Array.isArray(item.loc) ? item.loc : [];
      const fieldName = loc[loc.length - 1];
      if (typeof fieldName === "string" && item.msg) {
        fieldErrors[fieldName] = item.msg;
      }
    }
    return {
      kind: "validation",
      statusCode: 422,
      code: "validation_error",
      message:
        Object.keys(fieldErrors).length > 0
          ? "Please fix the highlighted input fields."
          : "Submitted input is invalid.",
      fieldErrors,
      shouldReload: false,
    };
  }

  const detail = data?.detail;
  const code = typeof detail === "object" && detail?.code ? detail.code : "api_error";
  const message =
    typeof detail === "object" && detail?.message
      ? detail.message
      : typeof detail === "string"
        ? detail
        : `Request failed with HTTP ${status}.`;
  const sessionStatus =
    typeof detail === "object" && detail?.status ? detail.status : null;

  return {
    kind: status === 409 ? "conflict" : status === 404 ? "not_found" : "server",
    statusCode: status,
    code,
    sessionStatus,
    message,
    fieldErrors: {},
    shouldReload: status === 409 || status === 404 || status === 503,
  };
}

export async function getSessionHistory(includeOpen = true) {
  const response = await apiClient.get("/sessions/history", {
    params: { include_open: includeOpen },
  });
  return response.data;
}

export async function createSession({ title, goal, duration }) {
  const payload = {
    title,
    duration,
    ...(goal && goal.trim() ? { goal: goal.trim() } : {}),
  };
  const response = await apiClient.post("/sessions/", payload);
  return response.data;
}

export async function startSession(sessionId) {
  const response = await apiClient.patch(`/sessions/${sessionId}/start`);
  return response.data;
}

export async function pauseSession(sessionId, reason) {
  const response = await apiClient.patch(`/sessions/${sessionId}/pause`, {
    reason,
  });
  return response.data;
}

export async function resumeSession(sessionId) {
  const response = await apiClient.patch(`/sessions/${sessionId}/resume`);
  return response.data;
}

export async function completeSession(sessionId) {
  const response = await apiClient.patch(`/sessions/${sessionId}/complete`);
  return response.data;
}
