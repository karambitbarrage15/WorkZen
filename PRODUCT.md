# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Knowledge workers, students, and software engineers scheduling and running focused deep-work sessions, alongside technical reviewers evaluating the Challenge 03 submission locally on Windows.

## Product Purpose

Help people plan focused work blocks, track interruptions with explicit reasons, stay inside a strict completion grace window, and review honest outcome statistics without Docker or external cloud dependencies.

## Positioning

Enforces strict server-owned session lifecycle rules rather than honor-system timers: at most 3 resumable pauses before a 4th pause automatically marks the block `interrupted`, an inclusive 10% completion grace deadline (`start_time + 66 * m` seconds) separating on-time from `overdue` finishes, and automatic `abandoned` expiration after one full planned duration of inactivity while paused.

## Operating Context

Used locally on a desktop or laptop browser (`http://localhost:3000`) backed by a local FastAPI + SQLite server (`http://localhost:8000`), often across multiple browser tabs or reloads while a live session is active or paused, alongside an OpenAPI-generated Python SDK (`deepwork_sdk`).

## Capabilities and Constraints

- React 18 + Vite + Axios frontend communicating exclusively with the 6 FastAPI `/sessions` endpoints (`create_session`, `start_session`, `pause_session`, `resume_session`, `complete_session`, `get_session_history`).
- All lifecycle state, timestamps, `abandon_at` timeouts, `elapsed_seconds`, and terminal-only `summary` calculations (`completion_ratio = (completed + overdue) / total`) are authoritative on the backend.
- Required workflows: schedule a session (title, optional goal, positive integer minutes), start a scheduled session, pause an active session with a nonblank reason (4th pause transitions to `interrupted`), resume a non-expired paused session, complete an active session manually (`completed` or `overdue`), live countdown while active, tab-focus and expiry reconciliation, `409` state recovery, and viewing history with summary metrics and outcome distribution.
- Local Windows setup with no Docker.

## Evidence on Hand

- Seeded SQLite fixture (`seed_data.sql` / `deepwork.db`) with 1 `scheduled` session and 4 closed sessions (`completed`, `overdue`, `interrupted`, `abandoned`), 7 total pauses, and a 50% completion rate.
- Live Swagger UI at `http://localhost:8000/docs` and OpenAPI spec at `http://localhost:8000/openapi.json`.

## Product Principles

- Keep the active or paused session actionable immediately without hiding status, elapsed time, or abandonment deadlines.
- Enforce and surface backend lifecycle rules transparently so users understand why a pause, resume, or late completion behaves as it does.
- Recover cleanly on browser reload, tab switches, or HTTP `409` state conflicts by refreshing authoritative server state.
- Report productivity honestly: display on-time completions, late completions, interruptions, and abandoned blocks distinctly alongside the completion rate.
