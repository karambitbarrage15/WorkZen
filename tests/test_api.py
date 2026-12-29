"""HTTP acceptance tests covering the full Deep Work Session Tracker contract."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app import repository
from app.models import Interruption, WorkSession
from tests.conftest import utc


def _create_and_start(client: TestClient, clock, *, title: str = "Focus", duration: int = 50) -> int:
    created = client.post("/sessions/", json={"title": title, "duration": duration})
    assert created.status_code == 201
    session_id = created.json()["id"]
    clock.set(utc(9, 0, 0))
    started = client.patch(f"/sessions/{session_id}/start")
    assert started.status_code == 200
    return session_id


def test_openapi_and_swagger_ui_contract(client: TestClient) -> None:
    docs_res = client.get("/docs")
    assert docs_res.status_code == 200

    spec_res = client.get("/openapi.json")
    assert spec_res.status_code == 200
    spec = spec_res.json()

    expected_ops = {
        ("/sessions/", "post"): "create_session",
        ("/sessions/{session_id}/start", "patch"): "start_session",
        ("/sessions/{session_id}/pause", "patch"): "pause_session",
        ("/sessions/{session_id}/resume", "patch"): "resume_session",
        ("/sessions/{session_id}/complete", "patch"): "complete_session",
        ("/sessions/history", "get"): "get_session_history",
    }
    for (path, method), expected_op_id in expected_ops.items():
        operation = spec["paths"][path][method]
        assert operation["operationId"] == expected_op_id
        assert "sessions" in operation["tags"]


def test_creation_without_goal(client: TestClient) -> None:
    res = client.post("/sessions/", json={"title": "  Draft architecture  ", "duration": 50})
    assert res.status_code == 201
    body = res.json()
    assert body["title"] == "Draft architecture"
    assert body["goal"] is None
    assert body["scheduled_duration"] == 50
    assert body["status"] == "scheduled"
    assert body["start_time"] is None
    assert body["end_time"] is None
    assert body["pause_count"] == 0
    assert body["elapsed_seconds"] == 0
    assert body["abandon_at"] is None
    assert body["created_at"].endswith("Z")


@pytest.mark.parametrize(
    "payload",
    [
        {"title": "Valid", "duration": 0},
        {"title": "Valid", "duration": -15},
        {"title": "Valid", "duration": 25.5},
        {"title": "Valid", "duration": 25.0},
        {"title": "Valid", "duration": True},
        {"title": "   ", "duration": 25},
        {"title": "Valid", "duration": 25, "status": "active"},
    ],
)
def test_invalid_creation_inputs_return_422_and_do_not_persist(
    client: TestClient, test_env, payload: dict
) -> None:
    res = client.post("/sessions/", json=payload)
    assert res.status_code == 422

    with test_env["SessionFactory"]() as db:
        assert db.scalar(select(func.count(WorkSession.id))) == 0


def test_invalid_pause_reason_and_nonpositive_ids_return_422(client: TestClient, test_env) -> None:
    clock = test_env["clock"]
    sid = _create_and_start(client, clock)

    for bad_reason in ("", "   \t\n "):
        res = client.patch(f"/sessions/{sid}/pause", json={"reason": bad_reason})
        assert res.status_code == 422

    assert client.patch("/sessions/0/start").status_code == 422
    assert client.patch("/sessions/-5/start").status_code == 422

    with test_env["SessionFactory"]() as db:
        assert db.scalar(select(func.count(Interruption.id))) == 0


def test_missing_record_returns_404(client: TestClient) -> None:
    res = client.patch("/sessions/99999/start")
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "session_not_found"


def test_illegal_transitions_return_409_with_no_extra_interruptions(
    client: TestClient, test_env
) -> None:
    clock = test_env["clock"]
    created = client.post("/sessions/", json={"title": "Transitions", "duration": 50}).json()
    sid = created["id"]

    # Pause before start
    r1 = client.patch(f"/sessions/{sid}/pause", json={"reason": "Too early"})
    assert r1.status_code == 409
    assert r1.json()["detail"]["status"] == "scheduled"

    # Start, then start twice
    assert client.patch(f"/sessions/{sid}/start").status_code == 200
    r2 = client.patch(f"/sessions/{sid}/start")
    assert r2.status_code == 409
    assert r2.json()["detail"]["status"] == "active"

    # Resume while active
    r3 = client.patch(f"/sessions/{sid}/resume")
    assert r3.status_code == 409
    assert r3.json()["detail"]["status"] == "active"

    # Pause once, then attempt complete while paused
    assert client.patch(f"/sessions/{sid}/pause", json={"reason": "Quick break"}).status_code == 200
    r4 = client.patch(f"/sessions/{sid}/complete")
    assert r4.status_code == 409
    assert r4.json()["detail"]["status"] == "paused"
    assert r4.json()["detail"]["message"] == "Resume before completing."

    with test_env["SessionFactory"]() as db:
        assert db.scalar(select(func.count(Interruption.id)).where(Interruption.session_id == sid)) == 1


def test_normal_completion_after_two_pauses(client: TestClient, test_env) -> None:
    clock = test_env["clock"]
    sid = _create_and_start(client, clock, title="Normal completion", duration=50)

    clock.set(utc(9, 10))
    assert client.patch(f"/sessions/{sid}/pause", json={"reason": "Break 1"}).status_code == 200
    clock.set(utc(9, 15))
    assert client.patch(f"/sessions/{sid}/resume").status_code == 200

    clock.set(utc(9, 30))
    assert client.patch(f"/sessions/{sid}/pause", json={"reason": "Break 2"}).status_code == 200
    clock.set(utc(9, 35))
    assert client.patch(f"/sessions/{sid}/resume").status_code == 200

    clock.set(utc(9, 50))
    done = client.patch(f"/sessions/{sid}/complete")
    assert done.status_code == 200
    body = done.json()
    assert body["status"] == "completed"
    assert body["pause_count"] == 2
    assert body["elapsed_seconds"] == 3000
    assert body["abandon_at"] is None


def test_pause_threshold_marks_fourth_pause_interrupted(client: TestClient, test_env) -> None:
    clock = test_env["clock"]
    sid = _create_and_start(client, clock, title="Threshold test", duration=50)

    for idx, minute in enumerate((5, 10, 15), start=1):
        clock.set(utc(9, minute))
        p = client.patch(f"/sessions/{sid}/pause", json={"reason": f"Pause {idx}"})
        assert p.status_code == 200
        assert p.json()["status"] == "paused"
        assert p.json()["pause_count"] == idx

        clock.set(utc(9, minute + 1))
        r = client.patch(f"/sessions/{sid}/resume")
        assert r.status_code == 200
        assert r.json()["status"] == "active"

    clock.set(utc(9, 20))
    fourth = client.patch(f"/sessions/{sid}/pause", json={"reason": "Fourth interruption"})
    assert fourth.status_code == 200
    body = fourth.json()
    assert body["status"] == "interrupted"
    assert body["pause_count"] == 4
    assert body["end_time"] == "2026-04-18T09:20:00Z"
    assert body["abandon_at"] is None


@pytest.mark.parametrize(
    ("complete_time", "expected_status"),
    [
        (utc(9, 55, 0), "completed"),
        (utc(9, 55, 1), "overdue"),
        (utc(10, 0, 0), "overdue"),
    ],
)
def test_deadline_allowance_boundaries(
    client: TestClient, test_env, complete_time, expected_status: str
) -> None:
    clock = test_env["clock"]
    clock.set(utc(8, 55, 0))
    sid = _create_and_start(client, clock, title="Deadline", duration=50)

    clock.set(complete_time)
    res = client.patch(f"/sessions/{sid}/complete")
    assert res.status_code == 200
    assert res.json()["status"] == expected_status


def test_abandonment_boundaries_for_resume(client: TestClient, test_env) -> None:
    clock = test_env["clock"]

    clock.set(utc(8, 55, 0))
    s_on_time = _create_and_start(client, clock, title="Just before expiry", duration=50)
    clock.set(utc(9, 10, 0))
    assert client.patch(f"/sessions/{s_on_time}/pause", json={"reason": "Call 1"}).status_code == 200

    clock.set(utc(8, 55, 0))
    s_expired = _create_and_start(client, clock, title="At expiry", duration=50)
    clock.set(utc(9, 10, 0))
    assert client.patch(f"/sessions/{s_expired}/pause", json={"reason": "Call 2"}).status_code == 200

    clock.set(utc(9, 59, 59))
    r_ok = client.patch(f"/sessions/{s_on_time}/resume")
    assert r_ok.status_code == 200
    assert r_ok.json()["status"] == "active"

    clock.set(utc(10, 0, 0))
    r_expired = client.patch(f"/sessions/{s_expired}/resume")
    assert r_expired.status_code == 409
    assert r_expired.json()["detail"]["code"] == "pause_expired"
    assert r_expired.json()["detail"]["status"] == "abandoned"

    history = client.get("/sessions/history").json()
    abandoned_item = next(item for item in history["items"] if item["id"] == s_expired)
    assert abandoned_item["status"] == "abandoned"
    assert abandoned_item["end_time"] == "2026-04-18T10:00:00Z"


def test_restart_reconciles_expired_pause_in_history(test_env) -> None:
    clock = test_env["clock"]
    app = test_env["app"]

    with TestClient(app) as client1:
        sid = _create_and_start(client1, clock, title="Downtime abandon", duration=50)
        clock.set(utc(9, 10, 0))
        assert client1.patch(f"/sessions/{sid}/pause", json={"reason": "Stepped away"}).status_code == 200

    # Advance past abandonment and simulate app restart via a fresh TestClient lifespan.
    clock.set(utc(10, 30, 0))
    with TestClient(app) as client2:
        history = client2.get("/sessions/history").json()
        assert len(history["items"]) == 1
        item = history["items"][0]
        assert item["id"] == sid
        assert item["status"] == "abandoned"
        assert item["end_time"] == "2026-04-18T10:00:00Z"
        assert item["elapsed_seconds"] == 3600


def test_terminal_states_reject_all_actions_without_mutation(client: TestClient, test_env) -> None:
    clock = test_env["clock"]

    # 1. completed
    s_comp = _create_and_start(client, clock, title="Done", duration=50)
    clock.set(utc(9, 50))
    assert client.patch(f"/sessions/{s_comp}/complete").status_code == 200

    # 2. overdue
    clock.set(utc(8, 55))
    s_over = _create_and_start(client, clock, title="Late", duration=50)
    clock.set(utc(10, 0))
    assert client.patch(f"/sessions/{s_over}/complete").status_code == 200

    # 3. interrupted
    clock.set(utc(8, 55))
    s_intr = _create_and_start(client, clock, title="Interrupted", duration=50)
    for idx in range(1, 4):
        clock.set(utc(9, idx * 5))
        assert client.patch(f"/sessions/{s_intr}/pause", json={"reason": f"P{idx}"}).status_code == 200
        clock.set(utc(9, idx * 5 + 1))
        assert client.patch(f"/sessions/{s_intr}/resume").status_code == 200
    clock.set(utc(9, 25))
    assert client.patch(f"/sessions/{s_intr}/pause", json={"reason": "P4"}).status_code == 200

    # 4. abandoned
    clock.set(utc(8, 55))
    s_aban = _create_and_start(client, clock, title="Abandoned", duration=50)
    clock.set(utc(9, 10))
    assert client.patch(f"/sessions/{s_aban}/pause", json={"reason": "Dropped"}).status_code == 200
    clock.set(utc(10, 5))
    assert client.patch(f"/sessions/{s_aban}/resume").status_code == 409

    before_history = client.get("/sessions/history").json()
    before_by_id = {item["id"]: item for item in before_history["items"]}

    clock.set(utc(11, 0))
    for sid in (s_comp, s_over, s_intr, s_aban):
        assert client.patch(f"/sessions/{sid}/start").status_code == 409
        assert client.patch(f"/sessions/{sid}/pause", json={"reason": "After end"}).status_code == 409
        assert client.patch(f"/sessions/{sid}/resume").status_code == 409
        assert client.patch(f"/sessions/{sid}/complete").status_code == 409

    after_history = client.get("/sessions/history").json()
    after_by_id = {item["id"]: item for item in after_history["items"]}
    assert after_by_id == before_by_id


def test_concurrent_http_pauses_allow_only_one_success(test_env) -> None:
    app = test_env["app"]
    clock = test_env["clock"]

    with TestClient(app) as client:
        sid = _create_and_start(client, clock, title="HTTP concurrency", duration=50)
        clock.set(utc(9, 10))

        def send_pause(reason: str) -> int:
            with TestClient(app) as worker_client:
                return worker_client.patch(f"/sessions/{sid}/pause", json={"reason": reason}).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            statuses = sorted(pool.map(send_pause, ["Thread 1", "Thread 2"]))

        assert statuses == [200, 409]
        with test_env["SessionFactory"]() as db:
            count = db.scalar(select(func.count(Interruption.id)).where(Interruption.session_id == sid))
            assert count == 1


def test_atomicity_failure_returns_500_without_partial_writes(
    test_env, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = test_env["app"]
    clock = test_env["clock"]

    with TestClient(app, raise_server_exceptions=False) as client:
        sid = _create_and_start(client, clock, title="HTTP atomicity", duration=50)
        clock.set(utc(9, 10))

        def _boom(*_args, **_kwargs) -> None:
            raise RuntimeError("Simulated mid-transaction crash")

        monkeypatch.setattr(repository, "update_session_state", _boom)

        res = client.patch(f"/sessions/{sid}/pause", json={"reason": "Should rollback"})
        assert res.status_code == 500
        assert res.json()["detail"]["code"] == "internal_server_error"

    with test_env["SessionFactory"]() as db:
        row = db.get(WorkSession, sid)
        assert row is not None
        assert row.status == "active"
        assert db.scalar(select(func.count(Interruption.id)).where(Interruption.session_id == sid)) == 0


def test_history_empty_and_seed_fixture(client: TestClient, test_env) -> None:
    empty = client.get("/sessions/history")
    assert empty.status_code == 200
    assert empty.json()["items"] == []
    assert empty.json()["summary"] == {
        "total": 0,
        "completed": 0,
        "overdue": 0,
        "interrupted": 0,
        "abandoned": 0,
        "total_pauses": 0,
        "completion_ratio": 0.0,
    }

    seed_sql = (Path(__file__).resolve().parent.parent / "seed_data.sql").read_text(encoding="utf-8")
    raw_conn = test_env["engine"].raw_connection()
    try:
        raw_conn.executescript(seed_sql)
    finally:
        raw_conn.close()

    closed_only = client.get("/sessions/history").json()
    assert len(closed_only["items"]) == 4
    assert closed_only["summary"] == {
        "total": 4,
        "completed": 1,
        "overdue": 1,
        "interrupted": 1,
        "abandoned": 1,
        "total_pauses": 7,
        "completion_ratio": 0.5,
    }

    with_open = client.get("/sessions/history?include_open=true").json()
    assert len(with_open["items"]) == 5
    assert with_open["summary"] == closed_only["summary"]
    assert [item["status"] for item in with_open["items"]] == [
        "scheduled",
        "abandoned",
        "interrupted",
        "overdue",
        "completed",
    ]


def test_cors_allows_local_react_origin(client: TestClient) -> None:
    preflight = client.options(
        "/sessions/1/pause",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "PATCH",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert "PATCH" in preflight.headers["access-control-allow-methods"]
    assert "Content-Type" in preflight.headers["access-control-allow-headers"]

