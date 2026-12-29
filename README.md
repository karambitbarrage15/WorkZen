# Deep Work Session Tracker

A full-stack system to schedule, start, pause, resume, and complete focused deep work sessions with interruption tracking, productivity summaries, a React + Axios UI, a FastAPI + SQLite backend, Alembic migrations, and an OpenAPI-generated Python SDK (`deepwork_sdk`).

## Project Structure

```text
.
├── main.py                  # FastAPI entry point, lifespan reconciliation, CORS, error handlers
├── app/
│   ├── db.py                # SQLite engine, PRAGMA hooks, BEGIN IMMEDIATE helper, DI deps
│   ├── domain.py            # SessionStatus enum, pure lifecycle rules, deadlines, summary math
│   ├── models.py            # SQLAlchemy ORM mappings and UTCDateTime TypeDecorator
│   ├── repository.py        # Transactional queries, pause aggregates, updates
│   ├── routes.py            # Six /sessions endpoints under the `sessions` OpenAPI tag
│   ├── schemas.py           # Pydantic request, response, and structured error schemas
│   └── service.py           # Transactional orchestration and expiry reconciliation
├── alembic.ini              # Alembic configuration targeting project-root deepwork.db
├── migrations/              # Alembic migration scripts
├── seed_data.sql            # Transactional sample fixture (4 terminal + 1 scheduled session)
├── deepwork.db              # Pre-migrated sample SQLite database populated with seed_data.sql
├── requirements.txt         # Pinned backend Python dependencies
├── tests/                   # Unit, service concurrency/atomicity, and HTTP acceptance tests
├── frontend/                # React + Vite + Axios client running on port 3000
├── deepwork_sdk/            # Python SDK generated via OpenAPI Generator CLI
├── openapitools.json        # Pinned OpenAPI Generator CLI version (7.29.0)
├── setupdev.bat             # Windows setup script (venv, pip, Alembic, npm install)
└── runapplication.bat       # Windows launcher starting API and UI in separate windows
```

## Prerequisites (Windows, No Docker)

- **Python** 3.12+ (`python` on `PATH`)
- **Node.js & npm** (tested with Node `v22.23.4`, npm `10.9.9`)
- **Java Runtime** 17+ (only needed to regenerate `deepwork_sdk`; tested with OpenJDK `17.0.21.1`)
- **OpenAPI Generator CLI** (`@openapitools/openapi-generator-cli@2.45.0` / generator `7.29.0`) if regenerating the SDK

## Setup & Running Locally

### 1. Automated Setup

Run from Command Prompt or PowerShell in the repository root:

```bat
setupdev.bat
```

`setupdev.bat` creates `env\` if missing, installs `requirements.txt`, runs `alembic upgrade head` against `deepwork.db`, and runs `npm install` inside `frontend\`. Running it again preserves existing database rows.

### 2. Optional: Reset & Load Sample Seed Data

`deepwork.db` in the repository is already migrated and seeded with `seed_data.sql`. To recreate a fresh seeded database from scratch:

```bat
del deepwork.db
call env\Scripts\activate.bat
alembic upgrade head
python -c "import sqlite3, pathlib; c = sqlite3.connect('deepwork.db'); c.executescript(pathlib.Path('seed_data.sql').read_text(encoding='utf-8')); c.close()"
```

> `seed_data.sql` is transactional and targets a freshly migrated, empty database. Application startup never auto-seeds.

### 3. Launch Backend and Frontend

```bat
runapplication.bat
```

This opens two separate console windows (**Deep Work API** and **Deep Work UI**) showing live logs for each process:

- **Frontend UI**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### 4. Shutdown

Press `Ctrl+C` inside both the **Deep Work API** and **Deep Work UI** console windows (or close both windows).

## Lifecycle Rules & Timing Assumptions

- **State Transitions**:
  - `scheduled` -> `active` via `PATCH /sessions/{id}/start`
  - `active` -> `paused` via `PATCH /sessions/{id}/pause` with a nonblank `reason` (pauses 1, 2, and 3)
  - `active` -> `interrupted` immediately on the **4th** pause (records reason and sets `end_time`)
  - `paused` -> `active` via `PATCH /sessions/{id}/resume` if before abandonment
  - `active` -> `completed` or `overdue` via `PATCH /sessions/{id}/complete`
  - Terminal states (`completed`, `overdue`, `interrupted`, `abandoned`) reject all transitions with HTTP `409`.
- **10% Completion Deadline**: For `m` planned minutes, the deadline is `start_time + 66 * m` seconds (exact timestamp comparison). Completing at or before the deadline produces `completed`; completing later produces `overdue`. Active sessions remain `active` until manually completed.
- **Elapsed Duration**: Counts wall-clock seconds from `start_time` to `end_time` (or current server UTC time while open), including pauses, because the schema logs pause times without resume timestamps.
- **Abandonment Timeout**: A paused session remains resumable for `1 * scheduled_duration` minutes after its latest pause (`abandon_at`). At or after `abandon_at`, any action persists `abandoned` with `end_time = abandon_at` and returns HTTP `409`. Expired pauses are also reconciled on server startup and evaluated consistently during `GET /sessions/history`.
- **Completion Ratio**: Computed across terminal sessions only as `(completed + overdue) / total` (or `0.0` when `total == 0`), while `overdue` is displayed separately for visibility.

## Python SDK Installation & Regeneration

### Install & Smoke Test

With `env` activated and the backend running on `http://localhost:8000`:

```bat
python -m pip install ./deepwork_sdk
```

Run from outside the source tree:

```python
from deepwork_sdk import ApiClient, Configuration, PauseRequest, SessionCreate
from deepwork_sdk.api.sessions_api import SessionsApi

config = Configuration(host="http://localhost:8000")
with ApiClient(config) as client:
    api = SessionsApi(client)
    created = api.create_session(SessionCreate(title="SDK check", goal="Verify SDK", duration=50))
    api.start_session(created.id)
    api.pause_session(created.id, PauseRequest(reason="Quick break"))
    api.resume_session(created.id)
    api.complete_session(created.id)
    history = api.get_session_history()
    print(history.summary.completion_ratio)
```

> `ApiClient()` without arguments also targets `http://localhost:8000` via the OpenAPI `servers` configuration.

### Regenerate SDK

Tested with `@openapitools/openapi-generator-cli@2.45.0` and OpenAPI Generator `7.29.0` (OpenJDK `17.0.21.1`):

```bat
npm install -g @openapitools/openapi-generator-cli
openapi-generator-cli validate -i http://localhost:8000/openapi.json
openapi-generator-cli generate -i http://localhost:8000/openapi.json -g python -o deepwork_sdk --additional-properties=packageName=deepwork_sdk
python -m pip install ./deepwork_sdk
```

## Verification Commands & Observed Results

- **Backend unit, concurrency, atomicity & acceptance tests**:
  ```bat
  env\Scripts\python.exe -m pytest tests -q
  ```
  Observed: `35 passed` (covers domain rules, Alembic/SQLite persistence, concurrency serialization via `BEGIN IMMEDIATE`, rollback atomicity, startup pause reconciliation, deadline/abandonment boundaries, CORS, and seeded history aggregates).

- **Full workspace pytest run (including generated SDK tests)**:
  ```bat
  env\Scripts\python.exe -m pytest -q
  ```
  Observed: `52 passed` (`35` tests in `tests/` plus `17` generated unit tests in `deepwork_sdk/test/`).

- **Frontend production build**:
  ```bat
  cd frontend && npm run build
  ```
  Observed: `vite build` succeeded (`95 modules transformed`, exit code `0`).

- **SDK generation & out-of-tree smoke test**:
  Observed: `openapi-generator-cli validate` passed (`No validation issues detected`); `deepwork_sdk` installed cleanly; out-of-tree test executed all 5 mutations + `get_session_history` (`completion_ratio: 1.0`) and verified HTTP `409 ConflictException` on a second completion.
