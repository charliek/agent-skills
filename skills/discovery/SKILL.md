---
name: discovery
description: Run a structured read-only codebase, architecture, or ecosystem investigation using parallel research subagents and publish a multi-page interactive HTML report on Parcel with Nord All-Sans styling and architecture diagrams.
argument-hint: "<topic, system, or questions to investigate>"
disable-model-invocation: true
---

# Discovery

Investigate a codebase, architecture, migration problem, or technical ecosystem thoroughly without modifying repository code, then publish a crisp, readable visual brief (HTML on Parcel when `parcel` is available, or Markdown when offline).

## 1. Frame the Investigation

From `$ARGUMENTS`, identify:
- The **core questions** the user needs answered.
- The **repositories, tools, or external systems** in scope.
- Any **constraints or decisions** the findings will feed into (e.g., an upcoming `/gauntlet` or `/gauntlet-html` plan).

## 2. Parallel Read-Only Research

1. Read `CLAUDE.md` / `AGENTS.md` / `README.md` in each repo in scope to orient on architecture and terminology.
2. Fan out **2–4 parallel read-only subagents** (using fast/mid-tier models for broad codebase scans, reserving stronger reasoning models for tricky cross-cutting synthesis), one per question or subsystem:
   - Every factual claim must carry a verified `file:line` reference or exact command output.
   - Verify CLI flags, config schemas, and API contracts directly against code or live `--help` — never guess from memory.
   - Surface hidden constraints: CI contract tests, platform quirks, deprecation notices, version floors, and coupling boundaries.
3. Read load-bearing files yourself before synthesizing so nothing is second-hand.

## 3. Synthesize Findings

Organize findings around decisions rather than file dumps:
- **Executive Summary** — bottom-line findings up front (3–6 scannable bullets).
- **Current Architecture & Data Flow** — visual orthogonal pipeline and/or sequence diagrams showing how the system actually works today.
- **Deep-Dive Findings** — grouped by theme/subsystem with `file:line` citations, crisp tables, and concrete evidence.
- **Constraints, Hazards & Unknowns** — edge cases, hidden tests, version ceilings, or unanswered questions that need live testing.
- **Recommended Options & Next Steps** — concrete paths forward with explicit tradeoffs, ready to feed into `/gauntlet` or `/gauntlet-html`.

## 4. Publish Visual Parcel Report (Preferred)

When `parcel` is installed and authenticated, publish a clean multi-page or single-page static HTML Parcel following [references/visual-guide.md](references/visual-guide.md):
- High-contrast **Nord Light / Dark** palette (`--ink: #11161f` light / `#f5f7fb` dark), **All Sans** typography (`17.5px/1.7` base, `880px` reading column), and inline SVG **Sun / Moon** theme toggle.
- Custom inline SVG diagrams (uppercase lane headers, 3-tier solid/primary/dashed-accent semantics, foundation invariants band, numbered-step lifelines) — no generic mermaid dumps or unstyled walls of text.
- If the investigation spans distinct subsystems, use a clean multi-page Parcel (`index.html` overview + focused sub-pages linked via a sticky top nav bar).
- Publish privately by default (`parcel publish <dir> --slug <repo>/<slug> --private --kind discovery`), inspect rendered pages cleanly, and return the clickable URL alongside a concise 5-line executive takeaway in chat. Defer to the installed `parcel` skill for advanced CLI/sandbox API details, or run `parcel skill show` / `parcel <cmd> --help` instead of guessing flags.
