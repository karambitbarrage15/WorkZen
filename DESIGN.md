---
name: WorkZen — Deep Work Session Tracker
description: Redis-inspired deep-teal operator workbench for timed focus sessions, interruption tracking, and outcome telemetry.
colors:
  canvas-teal: "#091A23"
  topbar-teal: "#07151D"
  surface-teal: "#0D212C"
  surface-hover: "#122B38"
  input-well: "#06131A"
  border-subtle: "#163341"
  border-strong: "#2D4754"
  text-primary: "#F5F9FA"
  text-secondary: "#B6C7CF"
  text-muted: "#829CA8"
  crimson: "#FF4438"
  crimson-fill: "#351D22"
  crimson-fill-hover: "#4A252D"
  volt: "#DCFF1E"
  cyan: "#38BDF8"
  amber: "#FBBF24"
  emerald: "#2EE59D"
typography:
  display:
    fontFamily: "Space Grotesk, system-ui, -apple-system, sans-serif"
    fontSize: "clamp(2.25rem, 4.2vw, 3.35rem)"
    fontWeight: 700
    lineHeight: 1.07
    letterSpacing: "-0.03em"
  headline:
    fontFamily: "Space Grotesk, system-ui, -apple-system, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "-0.02em"
  section-title:
    fontFamily: "Space Grotesk, system-ui, -apple-system, sans-serif"
    fontSize: "1.05rem"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "-0.015em"
  body:
    fontFamily: "Space Grotesk, system-ui, -apple-system, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  label:
    fontFamily: "Space Grotesk, system-ui, -apple-system, sans-serif"
    fontSize: "0.84rem"
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: "0em"
  mono-clock:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, monospace"
    fontSize: "1.45rem"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
  mono-data:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, monospace"
    fontSize: "0.88rem"
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: "0em"
    fontFeature: "tnum"
rounded:
  xs: "4px"
  sm: "5px"
  md: "6px"
  lg: "8px"
  pill: "999px"
spacing:
  xs: "6px"
  sm: "12px"
  md: "16px"
  lg: "20px"
  xl: "24px"
components:
  button-primary:
    backgroundColor: "{colors.crimson-fill}"
    textColor: "#FFFFFF"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "9px 15px"
  button-primary-hover:
    backgroundColor: "{colors.crimson-fill-hover}"
    textColor: "#FFFFFF"
    rounded: "{rounded.sm}"
    padding: "9px 15px"
  button-secondary:
    backgroundColor: "{colors.border-subtle}"
    textColor: "{colors.text-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "9px 15px"
  panel:
    backgroundColor: "{colors.surface-teal}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.lg}"
    padding: "24px"
  input:
    backgroundColor: "{colors.input-well}"
    textColor: "{colors.text-primary}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "9px 11px"
---

# Design System: WorkZen — Deep Work Session Tracker

## Overview

**Creative North Star: "The Redis Telemetry Workbench"**

WorkZen treats deep work tracking as an engineering instrumentation surface rather than a generic light-mode SaaS dashboard. Grounded in deep oceanic midnight teal (`#091A23`), every functional region sits on flat `#0D212C` surfaces divided by crisp `1px` teal hairlines (`#163341`) without drop shadows, decorative gradients, or nested card boxes.

Interaction clarity comes from restrained contrast: primary actions use Redis's dark crimson fill (`#351D22`) framed by a razor-sharp `#FF4438` border, active timers and completion rates pulse in Volt Lime (`#DCFF1E`), and all live counters, timestamps, and durations lock to tabular `JetBrains Mono` digits so numbers never jitter while ticking.

**Key Characteristics:**
- Deep oceanic teal ground (`#091A23`) with zero drop shadows and explicit `1px` structural borders (`#163341` and `#2D4754`).
- Asymmetric two-column Operate layout (`1.4fr / 0.9fr` on desktop) keeping the active/paused Focus Bench alongside the Schedule Composer and above the full-width Telemetry Summary and History Ledger.
- Self-hosted variable `Space Grotesk` for UI hierarchy paired with tabular `JetBrains Mono` for clocks, durations, counts, and timestamps.
- Signature Horizon Grace Rail displaying elapsed time relative to planned duration and the exact `+10%` completion deadline.

## Colors

A dark oceanic teal palette calibrated for long-focus legibility, pairing cool slate-teal neutrals with crimson CTA outlines and high-contrast semantic state indicators.

### Primary & Surface Neutrals
- **Midnight Oceanic Ground** (`#091A23`): Root canvas background.
- **Command Topbar Teal** (`#07151D`): Sticky header background at `96%` opacity.
- **Workbench Surface Teal** (`#0D212C`): Main panel surface for Open Sessions, Scheduler, Summary, and History.
- **Hover Surface Teal** (`#122B38`): Row hover and secondary ghost hover fill.
- **Recessed Input Well** (`#06131A`): Form inputs, telemetry gauge inset, summary hairline cells, and chart tracks.
- **Subtle Structural Divider** (`#163341`): Default `1px` panel border, section divider, and table row rule.
- **Strong Interactive Border** (`#2D4754`): Input borders, secondary button borders, and ghost control borders.
- **Ice White Primary Text** (`#F5F9FA`): Headings, titles, and primary numeric values.
- **Cool Teal Secondary Text** (`#B6C7CF`): Goals, field labels, and supporting explanations.
- **Muted Slate-Teal Text** (`#829CA8`): Metadata captions, table headers, and abandoned status labels.

### Accents & Semantic States
- **Signal Crimson** (`#FF4438`): Primary CTA outline, focus ring (`2px solid`), caret color, required asterisk, and `interrupted` outcome signal, paired with **Crimson Fill** (`#351D22`) and **Crimson Hover** (`#4A252D`).
- **Volt Lime** (`#DCFF1E`): Active running indicator dot, live countdown digits, horizon rail on-track fill, and Completion Rate readout.
- **Telemetry Cyan** (`#38BDF8`): `completed` (Completed On Time) metric and outcome bar.
- **Grace Amber** (`#FBBF24`): `paused` and `overdue` (Completed Late) warning indicators, grace-window fill, and abandonment timeout banner.
- **Complete Emerald** (`#2EE59D`): Border and text accent (`#D7FFF0` over `#103227`) for the manual Complete action.

**The Flat Border Rule.** Separate surfaces with `1px` borders (`#163341` or `#2D4754`) and tonal value shifts (`#06131A` vs. `#0D212C` vs. `#091A23`), never drop shadows or one-sided border stripes.

**The Restrained Crimson Rule.** Reserve `#FF4438` borders and `#351D22` fills for primary commit actions (`Schedule Session`, `Start`, `Resume`, `Confirm Pause`, active filter/preset chip) and critical `interrupted`/error alerts.

## Typography

**UI / Display Font:** `Space Grotesk` (self-hosted variable WOFF2 in `frontend/public/fonts/`), selected to match the pinned `redis.io` reference.
**Measurement / Data Font:** `JetBrains Mono` (self-hosted variable WOFF2) with `font-variant-numeric: tabular-nums` (`tnum`) reserved strictly for clocks, timestamps, duration inputs, pause counters, and metric figures.

### Hierarchy
- **Display (`hero-title`)** (`700`, `clamp(2.25rem, 4.2vw, 3.35rem)`, line-height `1.07`, tracking `-0.03em`): Landing hero thesis headline (`Focus tracking that enforces your plan.`).
- **Headline (`brand-name`)** (`700`, `1.125rem`, line-height `1.5`, tracking `-0.02em`): Top bar application title (`Deep Work Session Tracker`, `1rem` below `640px`), paired with flush-aligned `<BrandMark size={18} />` (`viewBox="3.9 2.5 24.2 26.5"`).
- **Section Title (`h2`)** (`700`, `1.05rem` in tracker panels; `1.5rem–1.6rem` on landing sections, line-height `1.5`, tracking `-0.02em`): Panel and landing section headings.
- **Body** (`400`, `0.9375rem`, line-height `1.5`): Form inputs, descriptions, and empty-state guidance (`65ch` max measure).
- **Label** (`600`, `0.84rem`, line-height `1.5`): Form labels, buttons, and filter pills.
- **Mono Clock** (`700`, `1.45rem`, line-height `1.5`, tracking `-0.02em`, `tnum`): Live `MM:SS` countdown timer inside an active session.
- **Mono Data** (`600`, `0.88rem`, line-height `1.5`, `tnum`): Table measurements, duration chips, timestamps, and summary cell counts.

## Layout

Centered `1240px` workspace container (`24px` horizontal padding on desktop, `16px` below `960px`) beneath a sticky full-bleed `topbar`. Desktop (`> 960px`) splits the first row into `minmax(0, 1.4fr) minmax(320px, 0.9fr)` with `20px` grid gaps (`Open Sessions` on the left, `Schedule a Deep Work Session` on the right), followed by full-width `Productivity Summary` and `History & Session Ledger` panels (`grid-column: 1 / -1`). Below `960px`, panels collapse into a single vertical stack.

Within `Productivity Summary`, `.stats-ledger` switches cleanly from a 7-column hairline grid on desktop (`1px` gap over `#163341` background) to `3` columns (`<= 960px`) and `2` columns (`<= 540px`) with `Completion Rate` spanning `1 / -1` so no orphan empty cell appears. Below `720px`, `History & Session Ledger` converts table rows into right-aligned key-value blocks via `data-label` attributes.

On `/` (`LandingPage`), the Persuade surface reuses the exact `1240px` shell (`56px` vertical section spacing): a `1.08fr / 0.92fr` hero split (`40px` gap) pairing the headline, CTAs, and 3-cell `.hero-proof-strip` beside the live `.hero-console` Quick-Start form; a 3-column `.rules-ledger` (`1px` `#163341` grid dividers); a `0.92fr / 1.08fr` `.sdk-split` with `.code-console`; and an anchored `.closing-cta` panel. All multi-column landing grids stack cleanly at `<= 960px`.

## Elevation & Depth

Flat tonal layering with **no box shadows** across panels, buttons, inputs, and charts. Hierarchy relies on background steps (`#06131A` recessed wells < `#091A23` canvas < `#0D212C` panels < `#122B38` hover surfaces) and crisp `1px` perimeter borders.

## Shapes

Sharp functional geometry:
- **Subtle chips & badges**: `4px` radius (`rounded.xs`) on duration preset chips, status badges, and outcome filter pills.
- **Interactive controls**: `5px` radius (`rounded.sm`) on buttons, inputs, telemetry gauge inset, and bar tracks.
- **Panels & grouped ledgers**: `8px` radius (`rounded.lg`) on top-level `.panel` containers (`6px` radius on internal grouped ledger strips like `.stats-ledger`).
- **Live status indicator**: `999px` pill (`rounded.pill`) strictly for the top bar connection/session indicator pill.

## Components

- **Primary Button (`.btn-primary`)**: Sharp dark crimson CTA (`#351D22` fill, `1px solid #FF4438`, `#FFFFFF` text, `5px` radius, `9px 15px` padding; `7px 12px` for `.btn-sm`). Hover deepens to `#4A252D`; `:focus-visible` shows `2px solid #FF4438` with `2px` offset; `:disabled` drops to `0.45` opacity.
- **Secondary & Ghost Buttons (`.btn-secondary`, `.btn-ghost`, `.btn-success`)**: Secondary uses `#163341` fill / `#2D4754` border; Ghost uses transparent fill / `#2D4754` border; Complete uses `#103227` fill / `#2EE59D` border / `#D7FFF0` text.
- **Form Inputs & Preset Chips**: Recessed `#06131A` inputs (`1px solid #2D4754`, `5px` radius, `9px 11px` padding); invalid fields show `1px solid #FF4438` with `#FF8A80` inline alert copy; `25m / 50m / 90m` chips highlight selected presets in `#351D22` + `#FF4438`.
- **Open Sessions & Horizon Grace Rail**: Active and paused sessions sit directly inside `.focus-bench` separated by `1px` bottom hairlines (never nested cards). Active sessions display a `#06131A` inset `.telemetry-block` with a `1.45rem` Volt Lime countdown and an `8px` Horizon Grace Rail marking planned completion (`~90.91%`) ahead of the `10%` overdue cutoff.
- **Status Badges**: Monospace uppercase `4px` badges (`scheduled`, `active`, `paused`, `completed`, `overdue`, `interrupted`, `abandoned`) tinted consistently by semantic hue.
- **Top Navigation Bar (`.topbar`, `.topbar-nav`, `.nav-link`)**: Sticky `#07151D` bar at `96%` opacity with `Overview` (`/`), `Rules` (`/#rules`), `SDK` (`/#sdk`), `API Docs` (`/docs`), and `Tracker` (`/app`) links (`#0D212C` + `1px solid #163341` active state), live connection pill (`.live-pill`), and contextual action button (`Open Tracker` on `/` or `Refresh` on `/app`).
- **Global Site Footer (`.site-footer`, `.footer-grid`, `.footer-bottom`)**: Grounded `#07151D` band separated by a `1px solid #163341` top border across both `/` and `/app`, structured as a `1.5fr 1fr 1fr 1fr` desktop grid (`1fr` below `960px`) holding the flush `BrandMark` lockup and live API status line beside `Product`, `Developer API`, and `Engine Guardrails` columns above a hairline attribution bar.
- **Proof Strip & Rules Ledger (`.hero-proof-strip`, `.rules-ledger`, `.rule-head`)**: Flat `#0D212C` multi-column grids separated by `1px` `#163341` gutters; each rule places its `h3` heading first with an inline Volt Lime rule tag right beside it (`.rule-token`, never an eyebrow above the heading) and a recessed `#06131A` monospace trace line below.
- **Interactive SDK / Contract Console (`.code-console`, `.code-tab`)**: Recessed `#06131A` panel (`1px solid #163341`, `8px` radius) with `#0D212C` header bar, `Python SDK` / `HTTP Contract` tabs (`#351D22` + `#FF4438` when active), Copy button, and horizontally scrollable `0.82rem` JetBrains Mono block.
- **Closed Session Outcomes Bar Chart**: Four proportional vertical CSS bars inside `92px` `#0B1E28` tracks separated from the summary ledger by a top hairline rule (never a nested box), displaying exact numeric counts above each column.

## Do's and Don'ts

### Do:
- **Do** use `Space Grotesk` for all UI copy and restrict `JetBrains Mono` (`tabular-nums`) to live timers, counts, durations, and timestamps.
- **Do** keep panels flat (`#0D212C`, `1px solid #163341`, `0` box-shadow) and separate internal sections with hairline dividers instead of nested cards.
- **Do** keep the top bar `BrandMark` icon flush-aligned (`viewBox="3.9 2.5 24.2 26.5"`) with the primary hero/content edge on desktop (`24px` container padding) and prevent `.brand-name` line wrapping on narrow viewports.
- **Do** use full `1px` perimeter borders on banners, notices, and badges rather than single-sided accent stripes.

### Don't:
- **Don't** add decorative CSS grid-line gradients, drop shadows, gradient text, or glass blur backdrops onto the `#091A23` canvas.
- **Don't** use generic light-mode gray/white card stacks, emoji icons, or kickers/eyebrows above section titles.
- **Don't** add `!important` utility overrides or allow unaligned orphan cells in responsive summary grids.
