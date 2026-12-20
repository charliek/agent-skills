---
name: gauntlet-html
description: Visual Parcel edition of gauntlet — runs discovery, writes the canonical plan in ~/.claude/plans/<repo>/, runs the 3-seat cross-family model panel (opus, neon, sol) via craze, publishes a high-contrast Nord All-Sans interactive HTML decision brief on Parcel (content and diagrams first, interactive Q&A last with window.parcel.data persistence), executes gated milestones after owner answers, and updates the same Parcel URL to a Stage 2 Shipped Recap.
argument-hint: "<scope brief> | <panel-reviewed plan path>"
disable-model-invocation: true
---

# Gauntlet HTML (Parcel Visual Edition)

`/gauntlet-html` runs the full rigor of `/gauntlet` while replacing walls of terminal markdown at owner checkpoints with a calm, scannable, interactive **HTML Parcel** that evolves cleanly across two stages at the **same URL**:

- **Stage 1 — Decision & Plan Brief (Phase 3b pause):** Diagrams, architecture, panel review summary, milestones, and risks up front, followed by interactive Q&A at the bottom (with a live `Jump to Questions (X/N) ↓` strip at the top) persisted via `window.parcel.data`.
- **Stage 2 — Shipped Recap (Phase 6 completion):** Once PRs are open/merged and verified, update the **same Parcel URL** to reflect what shipped, final decisions locked, PR links, gate/test counts, review dispositions, and follow-ups.

## 1. Canonical Markdown Plan Always Comes First

The HTML Parcel is the visual lens for the owner — **never** the sole copy of the engineering spec:
1. Run Phase 0 (read `CLAUDE.md` / `AGENTS.md`), Phase 1 (parallel read-only discovery with `file:line` grounding), and Phase 2 (write `~/.claude/plans/<repo>/NNN-<slug>.md`).
2. Run Phase 3 (**3-seat cross-family panel review**: `opus`, `neon`, `sol` via `craze resolve --role panel --json` + `craze review --criteria plan`, plus a native read-only seat for your own family). Archive reviews under `~/.claude/plans/<repo>/NNN-<slug>/reviews/`, enforce `≥ 2/3` quorum, and update the canonical plan to `Rev 2`.

## 2. Build & Push the Stage 1 HTML Parcel

Use the pinned design system and starter files in `references/`:
- [references/theme.css](references/theme.css) — **Locked Nord Light & Polar Night Dark palette**, high-contrast ink (`#11161f` light / `#f5f7fb` dark), **All Sans** typography (`17.5px/1.7` base, `880px` reading column), and inline SVG **Sun / Moon icon** toggle.
- [references/diagram-guide.md](references/diagram-guide.md) — **Reference-style inline SVGs**: uppercase lane headers, 3-tier node semantics (solid neutral, solid primary-tinted core, dashed terracotta accent for new/changed paths), bottom foundation invariants band, and numbered-step vertical-lifeline sequence diagrams.
- [references/template.html](references/template.html) — Full self-contained starter template with live jump bar, Sun/Moon theme toggle, interactive Q&A cards, and `window.parcel.data` persistence (`decisions/answers`).

### Non-Negotiable Visual & UX Invariants

1. **Nord · All Sans · Sun/Moon Icon:** Do not swap themes, add serif headings, shrink body text below `17px`, or replace the Sun/Moon SVG icon button with text buttons.
2. **Content First → Questions Last:** Always put the architecture diagrams, panel summary, and milestone table *before* the questions so the owner reads with full context, paired with a sticky top `Questions (X/N) ↓` button and top jump strip.
3. **Nothing Pre-Selected:** Never pre-check a radio option on load. Clearly mark your recommended option with a badge + a **Recommended · Why** callout, while requiring an explicit owner click (or note) to mark a question addressed.
4. **Rich Multi-Sentence Question Context:** Give every question 2–4 sentences explaining *why this matters*, concrete stakes/edge cases, and rich per-option tradeoff descriptions so the owner can answer confidently without re-reading source code.
5. **Optional Free-Text Box on Every Question:** Include a textarea under every question that works *with or without* a radio selection (for nuance, proposing an alternative, or asking a follow-up question), plus a `Clear selection` button.
6. **Persist via `window.parcel.data`:** Save answers to collection `"decisions"`, key `"answers"` (immediate save on radio clicks + debounced auto-save on notes + explicit `Save answers` and `Clear all` controls, plus a local preview fallback). Gate write controls on **`Boolean(window.parcel.canWrite)`** (never `window.parcel.capabilities.dataWrite`, which does not exist and locks the page read-only) and never shadow the `parcel` global. Defer to the installed `parcel` skill when available; otherwise run `parcel skill show` or `parcel <cmd> --help` instead of guessing flags or `window.parcel` members.
7. **Publish Privately by Default:**
   ```bash
   parcel publish '<artifact-dir>/parcel' --slug '<repo>/plan-NNN-<slug>' --private --kind plan --label "Stage 1 Decision Brief"
   ```
   Hand back the clickable Parcel URL, the canonical plan path, and a short 3-line summary of the open questions, then **pause** for the owner to answer in the Parcel.

## 3. Read Owner Answers & Execute Milestones

When the owner says they answered in the Parcel:
1. Read their saved answers directly via CLI:
   ```bash
   parcel data get '<parcel-ref-or-id>' decisions answers
   ```
2. Check every question's `choice` AND `note`:
   - If the owner asked a follow-up question or proposed an alternative without a clear final lock, answer it briefly and confirm before mutating code.
   - Record all locked decisions (including merge policy: leave PR open vs auto-merge) in the canonical plan `~/.claude/plans/<repo>/NNN-<slug>.md`.
3. Execute **Phases 4 → 6** identically to `/gauntlet`:
   - Native subagents by default (fast/mid-tier models for mechanical work; stronger models for subtle code & prose); if the user explicitly requests a `craze` subagent model, query live `craze resolve` / `craze models` first and ask before substituting if unavailable.
   - One feature branch per changed repo (`feature/plan-NNN-<slug>`).
   - Every milestone passes the **full unpiped per-commit gate** (plus docs build when docs changed), optional simplify pass, and external review (`craze review --target sol` — or `--target astra` sparingly on high-risk milestones — falling back to `coderabbit review --agent` → cross-family `opus`/`neon` → complexity-scaled internal self-review) before committing.
   - Final cross-family branch review (`craze review --changes-since <merge-base>`), `§ Verified` appended to the canonical plan, PR opened and watched to green, obeying the locked merge policy.

## 4. Push Stage 2 Shipped Recap (Same Parcel URL)

After the PR is open (or merged per policy):
1. Update `<artifact-dir>/parcel/index.html` into a **Stage 2 — Shipped Recap** while keeping the exact same Nord All-Sans + Sun/Moon visual system:
   - Lifecycle ribbon showing all phases complete (`Done`).
   - Outcome summary banner with clickable PR URL(s), branch/commit SHAs, and gate pass counts.
   - Locked Decisions table (mirroring what the owner chose in Stage 1).
   - Architecture diagram updated to solid "shipped" state where appropriate.
   - Review findings & dispositions table + explicit follow-ups.
2. Publish to the **exact same `--slug`** so the existing Parcel URL updates seamlessly to the next version (`vN+1`):
   ```bash
   parcel publish '<artifact-dir>/parcel' --slug '<repo>/plan-NNN-<slug>' --label "Stage 2 Shipped Recap"
   ```

## Anti-Rationalization Table

| Temptation | Reality — Do This Instead |
|---|---|
| "I'll just dump the questions in chat — building the Parcel takes extra time." | The user explicitly invoked `/gauntlet-html` for visual diagrams, readable typography, and structured `parcel.data` Q&A. Always publish the Parcel. |
| "Let me pre-select my recommended radio buttons so they only have to click Save." | Never pre-select answers. Silent defaults hide real decisions; every selection must be an explicit owner click or note. |
| "Short one-line question descriptions are cleaner." | Short questions force the owner back into source files. Always write 2–4 sentences of context plus concrete per-option tradeoffs. |
| "Let me inline custom colors in SVG `<rect fill='#eef'>`." | Hardcoded SVG fills break Nord Dark mode. Always use CSS variables (`var(--primary-bg)`, `var(--diag-node-bg)`, `var(--alt-bg)`, etc.). |
| "The PR is open, we're done — no need to update the Parcel." | Always update the same Parcel URL to Stage 2 Shipped Recap so the link stays an accurate, durable record. |
