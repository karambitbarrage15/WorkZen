-- Seed fixture for Deep Work Session Tracker.
-- Target: a freshly migrated, empty SQLite database (run `alembic upgrade head` first).
-- Keep seeding separate from normal application startup.
-- Produces 4 terminal history items, 1 scheduled item, 7 total pauses, and a 50% completion ratio.

BEGIN TRANSACTION;

INSERT INTO sessions (id, title, goal, scheduled_duration, start_time, end_time, status, created_at) VALUES
    (1, 'System architecture design', 'Draft service boundaries and data model', 50, '2026-04-10 09:00:00', '2026-04-10 09:50:00', 'completed', '2026-04-10 08:50:00'),
    (2, 'API contract specification', 'Finalize OpenAPI schemas and error payloads', 50, '2026-04-11 09:00:00', '2026-04-11 10:00:00', 'overdue', '2026-04-11 08:50:00'),
    (3, 'Database migration debugging', 'Verify SQLite foreign keys and cascade rules', 50, '2026-04-12 09:00:00', '2026-04-12 09:20:00', 'interrupted', '2026-04-12 08:50:00'),
    (4, 'SDK documentation draft', 'Document installation and smoke test examples', 50, '2026-04-13 09:00:00', '2026-04-13 10:00:00', 'abandoned', '2026-04-13 08:50:00'),
    (5, 'Frontend integration polish', 'Review empty states and error recovery', 50, NULL, NULL, 'scheduled', '2026-04-14 08:50:00');

INSERT INTO interruptions (id, session_id, reason, pause_time) VALUES
    (1, 1, 'Team standup check-in', '2026-04-10 09:10:00'),
    (2, 1, 'Refill water and stretch', '2026-04-10 09:30:00'),
    (3, 3, 'Urgent production alert', '2026-04-12 09:05:00'),
    (4, 3, 'Slack message from reviewer', '2026-04-12 09:10:00'),
    (5, 3, 'Package delivery at door', '2026-04-12 09:15:00'),
    (6, 3, 'Ad-hoc triage call', '2026-04-12 09:20:00'),
    (7, 4, 'Unplanned meeting overrun', '2026-04-13 09:10:00');

COMMIT;
