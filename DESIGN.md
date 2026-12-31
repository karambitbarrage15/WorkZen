---
name: WorkZen — Deep Work Session Tracker
description: Warm Porcelain-and-Ink light-mode workbench featuring 60/30/10 Porcelain, Sandstone, and Burnt Copper proportions over a topographic paper background.
colors:
  canvas-porcelain: "#FBF8F3"
  topbar-sandstone: "#F3ECE0"
  surface-paper: "#FFFFFF"
  surface-hover: "#F9F5EE"
  input-sandstone: "#EFE8DC"
  border-subtle: "#D8CEBE"
  border-strong: "#B5A792"
  text-primary: "#221D18"
  text-secondary: "#483F36"
  text-muted: "#65594D"
  copper: "#B45309"
  copper-hover: "#92400E"
  forest-teal: "#0F766E"
  sky-blue: "#0369A1"
  ochre-gold: "#CA8A04"
  crimson-red: "#B91C1C"
  complete-emerald: "#15803D"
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
    backgroundColor: "{colors.copper}"
    textColor: "#FFFFFF"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "9px 15px"
  button-primary-hover:
    backgroundColor: "{colors.copper-hover}"
    textColor: "#FFFFFF"
    rounded: "{rounded.sm}"
    padding: "9px 15px"
  button-secondary:
    backgroundColor: "{colors.input-sandstone}"
    textColor: "{colors.text-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "9px 15px"
  panel:
    backgroundColor: "{colors.surface-paper}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.lg}"
    padding: "24px"
  input:
    backgroundColor: "{colors.input-sandstone}"
    textColor: "{colors.text-primary}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "9px 11px"
---

# Design System: WorkZen — Deep Work Session Tracker

## Overview

**Creative North Star: "The Topographic Paper Fieldbook"**

WorkZen frames deep-work session control on a warm daylight **Porcelain & Burnt Copper** (`60% / 30% / 10%`) editorial instrument aesthetic layered over a fixed **Topographic Contour Map** (`TerrainBackground`, adapted from `opsGaurd`). The root canvas uses warm uncoated porcelain (`#FBF8F3`) etched with low-opacity espresso ink contours and subtle Burnt Copper elevation lines, keeping all functional panels as crisp pure-paper sheets (`#FFFFFF`) framed by `1px` sandstone dividers (`#D8CEBE`) without drop shadows or glass blur.

Interaction hierarchy relies on clear light-mode contrast: primary commits use solid **Burnt Copper** (`#B45309`) with crisp `#FFFFFF` ink, live active focus clocks and rule telemetry pulse in **Deep Forest Teal** (`#0F766E`), and every numeric counter locks to tabular `JetBrains Mono` digits.

**Key Characteristics:**
- `60% / 30% / 10%` light proportioning: `#FBF8F3` Porcelain ground (`60%`), `#EFE8DC` / `#FFFFFF` Sandstone & Paper structure (`30%`), `#B45309` Burnt Copper actions (`10%`).
- Fixed subtle topographic SVG contour map (`TerrainBackground`) anchored behind the `z-index: 1` navigation header, workspace shell, and site footer.
- Self-hosted variable `Space Grotesk` for UI hierarchy paired with tabular `JetBrains Mono` for clocks, durations, counts, and timestamps.
- Clean semantic separation across all four session outcomes (`#0369A1` On Time blue, `#CA8A04` Late ochre gold, `#B91C1C` Interrupted crimson red, `#6B7280` Abandoned slate).

## Colors

### 60% / 30% / 10% Core & Neutrals
- **Porcelain Parchment** (`#FBF8F3`): Root daylight canvas behind `TerrainBackground` contours.
- **Sandstone Chrome** (`#F3ECE0`): Sticky top navigation header (`97%` opacity) and global site footer ground.
- **Crisp Paper Surface** (`#FFFFFF`): Elevated panels (`Hero Console`, `Rules Ledger`, `Closing CTA`, `Open Sessions`, `Schedule`, `Summary`, `History`).
- **Warm Hover Paper** (`#F9F5EE`): Table row hover, secondary hover, and rule trace pills.
- **Sandstone Well** (`#EFE8DC`): Recessed form inputs, telemetry gauges, KPI summary cells, and bar tracks.
- **Subtle Sandstone Border** (`#D8CEBE`): Default `1px` panel border, section divider, and table row rule.
- **Strong Interactive Border** (`#B5A792`): Input borders, secondary button borders, and ghost controls.
- **Espresso Ink** (`#221D18`), **Warm Umber** (`#483F36`), **Muted Taupe** (`#65594D`): Primary, secondary, and caption text hierarchy (`>= 4.5:1` contrast on `#FBF8F3` / `#FFFFFF` / `#EFE8DC`).

### Accents & Semantic States
- **Burnt Copper** (`#B45309`, hover `#92400E`): Primary CTA fill (`#FFFFFF` text), active filter/preset/code-tab fill, focus ring (`2px solid`), caret, and top-elevation terrain contour accent.
- **Deep Forest Teal** (`#0F766E`): Active session live dot, live countdown digits, horizon on-track fill, Completion Rate metric, and landing rule limit badges.
- **Sky Blue** (`#0369A1`): `completed` (Completed On Time) metric and outcome bar (`#E0F2FE` badge).
- **Ochre Gold** (`#CA8A04`): `paused` / `overdue` (Completed Late) warning indicators, grace-window fill, and abandonment pause banner (`#FEF9C3` badge), cleanly yellower than Burnt Copper CTAs.
- **Crimson Red** (`#B91C1C` text / `#DC2626` fill): `interrupted` outcome signal, field validation alerts, and error banners (`#FEE2E2` badge).
- **Complete Emerald** (`#15803D`): Manual Complete action (`#14532D` over `#E3F5EB`).

**The Topographic Paper Rule.** Keep panels flat `#FFFFFF` (`1px solid #D8CEBE`, `0` box-shadow, no `backdrop-filter` blur) floating cleanly above the fixed `TerrainBackground` contours (`opacity: 0.46`).

**The Clear Outcome Hue Rule.** Keep primary Burnt Copper (`#B45309`) visually separate from Ochre Gold (`#CA8A04` Late), Sky Blue (`#0369A1` On Time), and Red (`#B91C1C` Interrupted) so actions never look like warnings or failures.

## Typography

**UI / Display Font:** `Space Grotesk` (self-hosted variable WOFF2 in `frontend/public/fonts/`).
**Measurement / Data Font:** `JetBrains Mono` (self-hosted variable WOFF2) with `font-variant-numeric: tabular-nums` (`tnum`) reserved for clocks, timestamps, duration inputs, pause counters, and code blocks.

### Hierarchy
- **Display (`hero-title`)** (`700`, `clamp(2.25rem, 4.2vw, 3.35rem)`, line-height `1.07`, tracking `-0.03em`): Landing hero thesis headline (`Focus tracking that enforces your plan.`).
- **Headline (`brand-name`)** (`700`, `1.125rem`, line-height `1.5`, tracking `-0.02em`): Top bar application title (`Deep Work Session Tracker`, `1rem` below `540px`), paired with flush-aligned `<BrandMark size={18} />` (`viewBox="3.9 2.5 24.2 26.5"`).
- **Section Title (`h2`)** (`700`, `1.05rem` in tracker panels; `1.5rem–1.6rem` on landing sections, line-height `1.5`, tracking `-0.02em`): Panel and landing section headings.
- **Body** (`400`, `0.9375rem`, line-height `1.5`): Form inputs, descriptions, and empty-state guidance (`65ch` max measure).
- **Label** (`600`, `0.84rem`, line-height `1.5`): Form labels, buttons, and filter pills.
- **Mono Clock** (`700`, `1.45rem`, line-height `1.5`, tracking `-0.02em`, `tnum`): Live `MM:SS` countdown timer inside an active session.
- **Mono Data** (`600`, `0.88rem`, line-height `1.5`, `tnum`): Table measurements, duration chips, timestamps, and summary cell counts.

## Layout

Centered `1240px` workspace container (`24px` horizontal padding on desktop, `16px` below `960px`) anchored inside a `min-height: 100vh` flex root between the sticky `.topbar` and `.site-footer` (`z-index: 1` above the fixed `TerrainBackground`). Desktop (`> 960px`) uses `1.08fr / 0.92fr` hero split (`40px` gap) on `/` and `1.4fr / 0.9fr` workbench split (`20px` gap) on `/app`, stacking cleanly below `960px`.

## Elevation & Depth

Flat tonal paper layering with **no box shadows** across panels, buttons, inputs, and charts (`#EFE8DC` sandstone wells < `#FBF8F3` topographic canvas < `#FFFFFF` crisp paper panels).

## Shapes

- **Subtle chips & badges**: `4px` radius (`rounded.xs`) on duration preset chips, status badges, and outcome filter pills.
- **Interactive controls**: `5px` radius (`rounded.sm`) on buttons, inputs, telemetry gauge inset, and bar tracks.
- **Panels & grouped ledgers**: `8px` radius (`rounded.lg`) on `.panel` and `.code-console` (`6px` on `.stats-ledger`, `.banner`), while landing proof metrics, rules, and closing CTA use unboxed open hairline rules directly on the `#FBF8F3` topographic canvas.
- **Live status indicator**: `999px` pill (`rounded.pill`) strictly for `.live-pill` and `.horizon-track`.

## Components

- **Top Navigation Bar (`.topbar`, `.topbar-nav`, `.nav-link`)**: Sticky `#F3ECE0` band (`97%` opacity, `1px solid #D8CEBE` bottom rule) with `Overview` (`/`), `Rules` (`/#rules`), `SDK` (`/#sdk`), `API Docs` (`/docs`), and `Tracker` (`/app`) links (`#FFFFFF` + `1px solid #D8CEBE` active state), `.live-pill`, and primary/refresh CTA.
- **Topographic Terrain Background (`.terrain-background`, `TerrainBackground`)**: Fixed full-viewport `640x400` slice SVG vector contours in `#221D18` (`0.16` stroke-opacity) + `#B45309` highlight contour lines (`0.48–0.55` stroke-opacity) behind workspace chrome.
- **Primary & Secondary Buttons**: Primary `.btn-primary` uses solid `#B45309` fill (`#FFFFFF` text, hover `#92400E`); Secondary uses `#EFE8DC` fill (`1px solid #B5A792`, `#221D18` ink); Complete uses `#E3F5EB` / `#15803D` / `#14532D`.
- **Proof Strip & Asymmetric Rules Showcase (`.hero-proof-strip`, `.rules-showcase`, `.rules-spec-list`, `.rule-row`)**: Open hairline-separated telemetry bar and 2-column asymmetric spec layout (`0.82fr / 1.18fr` desktop split) directly over the topographic canvas — zero outer cards and zero inner boxed code pills, pairing heading-first `h3` with inline `#0F766E` Forest Teal rule tokens and unboxed `#B45309` monospace traces.
- **Interactive SDK / Contract Console (`.code-console`, `.code-tab`)**: Warm paper `#FDFBF7` code block (`1px solid #D8CEBE`, `8px` radius) with `#FFFFFF` underline-tab bar (`border-bottom: 2px solid #B45309` on active tab) and borderless ghost Copy control.
- **Global Site Footer (`.site-footer`, `.footer-grid`, `.footer-bottom`)**: `#F3ECE0` 4-column desktop band (`1.5fr 1fr 1fr 1fr`, `1fr` below `960px`) linking `Overview`, `Session Tracker`, `Lifecycle Rules`, `Python SDK Guide`, `Swagger UI (/docs)`, `OpenAPI 3.1 Schema`, `GitHub Repository`, and `Engine Guardrails`.

## Do's and Don'ts

### Do:
- **Do** keep `60% / 30% / 10%` light discipline (`#FBF8F3` canvas, `#EFE8DC` / `#FFFFFF` structure, `#B45309` Burnt Copper primary actions) with tabular `JetBrains Mono` digits for telemetry.
- **Do** keep `.brand-lockup` SVG `viewBox="3.9 2.5 24.2 26.5"` flush-aligned with left content edges (`0` alignment warnings across `/` and `/app`).
- **Do** keep panels `#FFFFFF` with full `1px` `#D8CEBE` borders over the `TerrainBackground` contour lines so text contrast stays `>= 4.5:1`.

### Don't:
- **Don't** re-introduce dark-mode fills, `backdrop-filter` blur, drop shadows, gradient text, or eyebrows above section headings.
- **Don't** reuse Burnt Copper `#B45309` directly for *Completed Late* (`#CA8A04` Ochre Gold) or *Interrupted* (`#B91C1C` / `#DC2626`).
