# 3-Seat Cross-Family Panel Procedure

Default panel seats: **`opus` (Anthropic)**, **`neon` (Google Gemini)**, **`sol` (OpenAI Codex)**.

## 1. Readiness Check
Verify before launching seats:
- [ ] Motivation, verified `file:line` current state, PINNED decisions
- [ ] Complete file map, measurable acceptance criteria, milestone breakdown, verification plan
- [ ] Standalone without prior conversation history

## 2. Resolve Routing & Launch in Parallel
1. Run `craze resolve --role panel --json` to inspect live routing.
2. Run **your own provider family's seat** as a native read-only subagent in your harness.
3. Run the **other two families' seats** in parallel via `craze review`:
   ```bash
   craze review --target <seat> --criteria plan \
     --prompt-file '<plan-path>' \
     --out '<plan-artifact-dir>/reviews/<seat>-rev1.md' \
     "Independent read-only plan review. Answer all 5 panel questions with file:line evidence, severity, and concrete fixes."
   ```
4. Never combine seats into one command or share one seat's output with another.

## 3. Shared Questions (Every Seat)
1. Is the plan standalone without conversation context?
2. Are acceptance criteria clear, actionable, and sufficient as exit criteria?
3. Does it include adequate test and verification coverage?
4. Does it match the repo's architectural patterns, contracts, and hidden gates?
5. What risks, security/concurrency edge cases, or gaps are missing?

## 4. Quorum, Quota Fallback & Synthesis
- `3/3` or `2/3`: panel-reviewed (2 seats is normal when one seat is out of quota — record the skipped seat in the plan header and proceed); incorporate valid findings into `Rev 2`.
- **Optional `grok` backup seat:** On higher-risk plans where a primary seat hits quota (or when needed to reach 2 seats, or when requested by the user), pull in `grok` via `craze review --target grok --criteria plan` (or `craze review --provider grok --criteria plan` on older `craze` builds without a built-in `grok` target).
- `1/3`: record `degraded panel (1/3)` and warn the user before implementing.
- `0/3`: stop; never treat self-review as a panel pass.
- Flag contradictions between seats for the user rather than choosing silently.
