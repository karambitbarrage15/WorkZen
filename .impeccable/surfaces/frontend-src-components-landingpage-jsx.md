---
version: 1
slug: "frontend-src-components-landingpage-jsx"
primary_target: "frontend/src/components/LandingPage.jsx"
related_targets: ["frontend/src/App.jsx","frontend/src/index.css"]
---

# Surface Brief: WorkZen Landing Page (`frontend/src/components/LandingPage.jsx`)

- **Mode**: `persuade`
- **Primary Target**: `frontend/src/components/LandingPage.jsx`
- **Related Targets**: `frontend/src/App.jsx`, `frontend/src/index.css`
- **Constraints**: Reuse the established `DESIGN.md` Redis dark-teal world (`#091A23`, `#0D212C`, `#FF4438`, `#351D22`, `#DCFF1E`, `Space Grotesk`, `JetBrains Mono`). Preserve `/` (Landing Page) -> `/app` (Session Tracker) SPA navigation, zero invented stats/claims, real backend health/history summary via `GET /sessions/history?include_open=true`, and working quick-schedule into `/app`.

## Direction contract

- **THESIS:** A Redis-world developer landing page that proves WorkZen's server-enforced deep-work discipline in the first viewport by placing a live Quick-Start Focus Console and real backend metrics directly beside the launch CTA rather than hiding behind static marketing fluff.
- **OWN-WORLD:** Deep oceanic midnight teal ground (`#091A23`), flat `#0D212C` structured surfaces framed by `1px solid #163341` hairline dividers, `#351D22` / `#FF4438` crimson-bordered primary actions, Volt Lime (`#DCFF1E`) active telemetry accents, self-hosted `Space Grotesk` headlines and `JetBrains Mono` measurement/code blocks.
- **STORY:** Visitors see how WorkZen prevents honor-system timer drift (3-pause limit, +10% completion grace, automatic abandonment) and can immediately schedule a block into `/app`, inspect the generated Python SDK (`deepwork_sdk`) and 6 OpenAPI endpoints, or open the full tracker.
- **FIRST VIEWPORT:** Sticky top navigation bar (`WorkZen` SVG mark, `Overview` `/` and `Tracker` `/app` links, live API status pill, `Open Tracker` CTA) above a split hero: left display headline `"Focus tracking that enforces your plan."`, concise value copy, `Launch Session Tracker` + `Inspect API Docs` CTAs, and 3-cell proof strip; right Quick-Start Focus Console displaying live sample/active backend telemetry plus an inline quick-schedule form (`Title`, `25m / 50m / 90m` duration, `Schedule & Open`).
- **FORM:** Console Launchpad (assigned lead, position 1 of dealt indices 3, 2, 5); `seed:cb2cca2613d68cbd`.
- **FINISH:** `"unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"`.
