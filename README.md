# Deep Work Session Tracker

A full-stack system to schedule, start, pause, resume, and complete focused deep work sessions with interruption tracking, productivity summaries, a React + Axios UI, a FastAPI + SQLite backend, Alembic migrations, and an OpenAPI-generated Python SDK (`deepwork_sdk`).

## Project Structure

```text
.
├── main.py                  # FastAPI entry point, lifespan reconciliation, CORS, error handlers
├── app/
│   ├── db.py                # SQLAlchemy engine (local SQLite + PRAGMA/BEGIN IMMEDIATE; optional Postgres URL)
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
├── setupdev.bat             # Windows setup script (venv, deps, SDK install, Alembic, npm install)
└── runapplication.bat       # Windows launcher starting API and UI in separate windows
```

## Prerequisites (Windows, No Docker)

- **Python** 3.12+ (`python` on `PATH`)
- **Node.js & npm** (tested with Node `v22.23.4`, npm `10.9.9`)
- **Java Runtime** 17+ (only required when regenerating `deepwork_sdk`; tested with OpenJDK `17.0.21.1`)
- **OpenAPI Generator CLI** (`@openapitools/openapi-generator-cli@2.45.0` / generator `7.29.0`) if regenerating the SDK

## Setup & Running Locally

### 1. Automated Setup

Run from the repository root (in **Windows Command Prompt** or **PowerShell**):

```bat
.\setupdev.bat
```

`.\setupdev.bat` performs the full local setup idempotently:
1. Creates `env\` if absent.
2. Installs `requirements.txt` into `env\`.
3. Installs the generated local Python SDK (`python -m pip install "./deepwork_sdk"`).
4. Runs `alembic upgrade head` against `deepwork.db` (preserving existing rows).
5. Runs `npm install` inside `frontend\`.

### 2. Optional: Reset & Load Sample Seed Data

`deepwork.db` in the repository is pre-migrated and populated with `seed_data.sql`. To reset and re-seed from scratch (**Windows Command Prompt**):

```bat
del deepwork.db
call env\Scripts\activate.bat
alembic upgrade head
python -c "import sqlite3, pathlib; c = sqlite3.connect('deepwork.db'); c.executescript(pathlib.Path('seed_data.sql').read_text(encoding='utf-8')); c.close()"
```

> `seed_data.sql` is transactional and targets a freshly migrated, empty database. Application startup never auto-seeds.

Expected sample totals before creating new sessions:
- **Default history (`GET /sessions/history`)**: `4` closed sessions — one per terminal status (`completed`, `overdue`, `interrupted`, `abandoned`).
- **History with open sessions (`GET /sessions/history?include_open=true`)**: `5` sessions total, including `1` `scheduled` session (`Frontend integration polish`).
- **Summary metrics (same in both responses)**: `7` total pauses and `50%` completion rate (`2` of `4` closed sessions — `1` completed on time + `1` completed late), with four equal outcome bars in the React chart.

### 3. Launch Backend and Frontend

From the repository root:

```bat
.\runapplication.bat
```

This opens two separate console windows (**Deep Work API** and **Deep Work UI**) showing live logs for each service:

- **Frontend UI (Overview Landing Page)**: http://localhost:3000/ (includes Quick-Start Focus Console, rules ledger, and Python SDK / HTTP snippets)
- **Session Tracker Workbench**: http://localhost:3000/app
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
  - `paused` -> `active` via `PATCH /sessions/{id}/resume` before abandonment
  - `active` -> `completed` or `overdue` via `PATCH /sessions/{id}/complete`
  - Terminal states (`completed`, `overdue`, `interrupted`, `abandoned`) reject all transitions with HTTP `409`.
- **10% Completion Deadline**: For `m` planned minutes, the deadline is `start_time + 66 * m` seconds (exact timestamp comparison; inclusive at `55:00` for a `50`-minute session, `overdue` afterward). Active sessions remain `active` until manually completed.
- **Elapsed Duration**: Counts wall-clock seconds from `start_time` to `end_time` (or current server UTC time while open), including pauses, because the schema logs pause times without resume timestamps.
- **Abandonment Timeout**: A paused session remains resumable for `1 * scheduled_duration` minutes after its latest pause (`abandon_at`). At or after `abandon_at`, any action persists `abandoned` with `end_time = abandon_at` and returns HTTP `409`. Expired pauses are also reconciled on server startup and evaluated consistently during `GET /sessions/history`.
- **Completion Rate**: Computed across closed (terminal) sessions only as `(completed + overdue) / total` (or `0.0` when `total == 0`), counting both on-time and late finishes while displaying `Completed On Time` and `Completed Late` separately.

## Python SDK Usage & Regeneration

### Using the Installed SDK

`.\setupdev.bat` installs `./deepwork_sdk` into `env\` automatically. To install or reinstall manually in **Windows Command Prompt**:

```bat
env\Scripts\python.exe -m pip install ./deepwork_sdk
```

With the backend running on `http://localhost:8000`, verify the default zero-argument client from outside the repository root (**Windows Command Prompt**):

```bat
call env\Scripts\activate.bat
cd /d "%TEMP%"
python
```

```python
from deepwork_sdk import ApiClient
from deepwork_sdk.api.sessions_api import SessionsApi

with ApiClient() as client:
    api = SessionsApi(client)
    print(api.get_session_history().summary.completion_ratio)
```

Full lifecycle smoke test:

```python
from deepwork_sdk import ApiClient, PauseRequest, SessionCreate
from deepwork_sdk.api.sessions_api import SessionsApi

with ApiClient() as client:
    api = SessionsApi(client)
    created = api.create_session(SessionCreate(title="SDK check", goal="Verify SDK", duration=50))
    api.start_session(created.id)
    api.pause_session(created.id, PauseRequest(reason="Quick break"))
    api.resume_session(created.id)
    api.complete_session(created.id)
    history = api.get_session_history()
    print(created.id, history.summary.completion_ratio)
```

### Regenerating the SDK (Only If the API Contract Changes)

Tested with `@openapitools/openapi-generator-cli@2.45.0` and OpenAPI Generator `7.29.0` (OpenJDK `17.0.21.1`). With the backend running:

```bat
npm install -g @openapitools/openapi-generator-cli
openapi-generator-cli validate -i http://localhost:8000/openapi.json
openapi-generator-cli generate -i http://localhost:8000/openapi.json -g python -o deepwork_sdk --additional-properties=packageName=deepwork_sdk
env\Scripts\python.exe -m pip install ./deepwork_sdk
```

## Verification Commands & Checklist

Run from the repository root (**Windows Command Prompt**):

```bat
.\setupdev.bat
env\Scripts\python.exe -m pip check
env\Scripts\python.exe -m pytest -q
npm --prefix frontend run build
.\runapplication.bat
```

### Automated Checks Verified

- [x] `.\setupdev.bat` — installs backend deps, `./deepwork_sdk`, applies `alembic upgrade head`, and installs frontend packages cleanly.
- [x] `env\Scripts\python.exe -m pip check` — `No broken requirements found.`
- [x] `env\Scripts\python.exe -m pytest -q` — `52 passed` (`35` tests in `tests/` + `17` generated tests in `deepwork_sdk/test/`).
- [x] `npm --prefix frontend run build` — `vite build` succeeded (`97 modules transformed`).

### Interactive Browser Checklist (Chrome / Playwright E2E)

- [x] Open `http://localhost:3000/`, `http://localhost:3000/app`, `http://localhost:8000/docs`, and `http://localhost:8000/openapi.json`; confirm all 6 operations appear and initial sample stats match (`4` closed sessions, `1` scheduled session, `7` pauses, `50%` completion rate, and 4 equal outcome bars).
- [x] Schedule (via Quick Schedule on `/` or Composer on `/app`), start, pause with a reason, resume, and complete a session; verify elapsed duration, `1` pause, updated History row, and outcome filter pills.
- [x] Reload `/app` while `active` and while `paused`; confirm live countdown and abandonment timeout notice persist.
- [x] Submit blank title and blank/whitespace-only pause reason; confirm inline validation errors appear without mutating records or producing console/5xx errors.
- [ ] Manual spot-check in browser (already covered in `tests/test_api.py`): pause and resume 3 times then submit a 4th pause (`interrupted`), wait 1 full planned duration while paused (`abandoned` / HTTP `409`), complete after `+10%` grace (`overdue`), and pause in a second tab to trigger focus refresh + HTTP `409` recovery.
