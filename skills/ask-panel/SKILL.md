---
name: ask-panel
description: Author or harden a standalone engineering plan through a 3-seat cross-family model panel (opus, neon, sol) routed via craze resolve and craze review, then synthesize and incorporate findings.
argument-hint: "<scope brief> | <existing plan path>"
disable-model-invocation: true
---

# Ask Panel

Write a standalone house-style plan (if none exists yet) and run a **3-seat cross-family model panel** (`opus`, `neon`, `sol`) in parallel, then synthesize and incorporate the findings into the plan.

## 1. Locate or Author the Plan

Follow [references/plan.md](references/plan.md):
1. If `$ARGUMENTS` is a single existing file path (after `~` expansion), review that plan.
2. Else if a plan is already active in this conversation, use it.
3. Else if the user gave a scope brief (in `$ARGUMENTS` or conversation), perform read-only discovery, write the standalone plan to `~/.claude/plans/<repo>/NNN-<slug>.md` (next free `NNN`, or honor an explicit in-repo convention), and continue.
4. Else check `~/.claude/plans/<repo>/` for the newest `*.md` and confirm; if none exists, ask for a brief or path and stop.

## 2. Pre-Panel Readiness Checklist

Before launching panel seats, verify the plan is complete and edit any gaps:
- [ ] Problem / motivation clearly stated
- [ ] Current state verified with real `file:line` references
- [ ] Design decisions PINNED (alternatives considered and why they lost)
- [ ] Concrete file map of paths to create or modify
- [ ] Measurable acceptance criteria mapped 1:1 to workstreams
- [ ] Standalone milestone units (`M1..Mn`) with gate, tier, `simplify`, and `review` marks
- [ ] Verification plan beyond unit tests
- [ ] Fully standalone — executable by a fresh session with zero chat history

## 3. Resolve & Launch Independent Seats in Parallel

Default 3-seat panel: **`opus` (Anthropic)**, **`neon` (Google Gemini)**, **`sol` (OpenAI Codex)**. Treat this as the default — the user or plan brief may override seats.

1. Query live panel routing so you never hardcode stale model IDs or call your own provider through `craze`:
   ```bash
   craze resolve --role panel --json
   ```
2. **Seat assignment:**
   - **Your own provider family's seat:** run as a **native read-only subagent** in your own harness (e.g., `research` / `explore` subagent on `opus` if you're in Claude Code, `neon` if you're in Antigravity, `sol` if you're in Codex).
   - **The other two provider families' seats:** run in parallel via **`craze review --criteria plan`**:
     ```bash
     craze review --target <seat> --criteria plan \
       --prompt-file '<plan-path>' \
       --out '<plan-artifact-dir>/reviews/<seat>-rev1.md' \
       "Review this plan independently (read-only). Answer all 5 panel questions with file:line evidence, severity, and concrete fixes."
     ```
     Attach any supporting research or evidence files with repeatable `--prompt-file`.
   - **Never combine seats** into one command or subagent — every seat must review independently without seeing another seat's output.

3. **Quota fallback & optional `grok` seat:**
   - **2 seats is a normal passing panel:** If one primary seat (commonly `sol`) is out of quota, `2/3` (`opus` + `neon`) passes quorum cleanly — note the skipped/quota-exhausted seat in the plan header and proceed.
   - **Optional `grok` backup seat (higher-risk plans or explicit request):** When a primary seat is out of quota on a higher-risk plan and you want a 3rd independent perspective (or when 2 seats are unavailable and you need a 2nd seat to reach quorum), optionally pull in `grok` via `craze review --target grok --criteria plan ...` (or `craze review --provider grok --criteria plan ...` on older `craze` builds without a built-in `grok` target). Do not pull in `grok` automatically on routine plans when 2 primary seats already succeeded unless the user asks for it.

4. **Shared review questions (every seat):**
   1. Is the plan standalone without conversation context?
   2. Are acceptance criteria clear, actionable, and sufficient as exit criteria?
   3. Does it include adequate test and verification coverage?
   4. Does it match the repository's architectural patterns, contracts, and hidden gates?
   5. What risks, security/concurrency edge cases, or gaps are missing?

## 4. Quorum Rules

- **3/3 or 2/3 seats succeeded:** Panel-reviewed — proceed to synthesis.
- **1/3 seat succeeded:** Record `degraded panel (1/3)` in the plan header and warn the user before anyone implements.
- **0/3 seats succeeded:** Stop and report the failures. **Never** treat a self-review as a panel pass.
- Empty output, non-zero exit, or timeout = failed seat (never "no findings").

## 5. Synthesize, Incorporate & Report

- Evaluate every finding on its merits — weight by multi-seat agreement and cited `file:line` evidence.
- When seats contradict each other, surface the contradiction explicitly to the user rather than silently picking one side.
- Incorporate all valid findings into the plan file (incrementing to `Rev 2`) and record a concise `Panel corrections` summary in the plan header.
- Report:
  - Quorum (`3/3`, `2/3`, or `degraded 1/3`) and archived review paths
  - Multi-seat consensus findings addressed
  - Single-seat findings addressed
  - Findings skipped and why
  - Any contradictions or open owner decisions
