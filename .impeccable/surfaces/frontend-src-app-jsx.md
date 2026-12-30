---
version: 1
slug: "frontend-src-app-jsx"
primary_target: "frontend/src/App.jsx"
related_targets: ["frontend/index.html","frontend/src/index.css","frontend/src/components/ScheduleForm.jsx","frontend/src/components/OpenSessions.jsx","frontend/src/components/HistorySection.jsx"]
---

# Surface Brief: Deep Work Session Tracker (`frontend/src/App.jsx`)

- **Mode**: `operate`
- **Primary Target**: `frontend/src/App.jsx`
- **Related Targets**: `frontend/index.html`, `frontend/src/index.css`, `frontend/src/components/ScheduleForm.jsx`, `frontend/src/components/OpenSessions.jsx`, `frontend/src/components/HistorySection.jsx`
- **Constraints**: Preserve all 6 FastAPI `/sessions` endpoints, exact server-owned lifecycle rules, pause reason entry, `abandon_at` countdown/recovery, 409 state reload, live countdown timer, and all summary/chart counts.

## Direction contract

- **THESIS:** A deep-teal operator workbench modeled after Redis's `#091A23` engineering surface (`Space Grotesk` + tabular `JetBrains Mono`), replacing the stacked white-cards-on-gray layout with an asymmetric live focus console paired beside scheduling and compact telemetry.
- **OWN-WORLD:** Deep oceanic midnight teal ground (`#091A23`), elevated `#0D212C` flat panels bounded by `1px solid #163341` structural dividers, Redis Signal Crimson `#FF4438` primary button outlines over `#351D22` fill (secondary actions `#163341` over `1px solid #2D4754`), Volt Lime `#DCFF1E` active indicator dot, self-hosted `Space Grotesk` UI typography and `JetBrains Mono` measurement readouts.
- **STORY:** Land directly in the workbench to monitor or control the active/paused focus session with its live countdown and `+10%` grace-window progress rail, queue or start the next session from the right rail, and inspect terminal session outcomes and completion rate below.
- **FIRST VIEWPORT:** A 56px top command bar (`WorkZen` geometric SVG emblem, live API/active state pill, `Refresh` action) above a 12-column desktop workspace (`7fr / 5fr`): left primary Focus Console (`active`/`paused` live session telemetry + inline pause-reason form + queued `scheduled` list), right Schedule Composer + Productivity Telemetry & Closed Session Outcomes bar chart, anchored below by the full-width Session History ledger.
- **FORM:** Asymmetric two-column Operate workbench with full-width bottom ledger; `seed: none (pinned)` — pinned by `"https://redis.io/ ... MAKE THE WEBSITE LIKE THIS"`.
- **FINISH:** `"unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"`.
