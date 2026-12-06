---
name: gauntlet
description: End-to-end engineering flow from scope brief to watched green PR — parallel discovery, standalone plan in ~/.claude/plans/<repo>/, 3-seat cross-family model panel (opus, neon, sol) via craze, pause to confirm execution, gated milestone commits with craze review, verification record, and PR watched to green. Pass an existing panel-reviewed plan path to resume directly at implementation.
argument-hint: "<scope brief> | <panel-reviewed plan path>"
disable-model-invocation: true
---

# Gauntlet

Run a substantial engineering effort end-to-end with high rigor and clear checkpoints.

- **New effort:** `$ARGUMENTS` is the scope brief (pinned decisions in the brief are settled). Execute Phases 0 → 3b, pause for owner confirmation, then execute Phases 4 → 6.
- **Resuming from a plan:** If `$ARGUMENTS` is a single path to an existing panel-reviewed plan file (its header records panel corrections), do Phase 0, read the plan, and start directly at Phase 4. Any trailing text after the path is extra run direction.
- **Flat orchestration:** The orchestrator spawns every subagent directly (no nested subagent trees) and executes panel, simplify, and gated-commit procedures inline from `references/` rather than emitting slash commands.

## Native Subagents First (and User-Directed `craze` Delegation)

- **Default:** Use your own harness's native subagents for discovery, simplification, and implementation. Choose tiers intentionally to balance quality and cost (fast/mid-tier models for mechanical scans, boilerplate, and routine tests; stronger reasoning models for architecture, prose, and subtle code).
- **Cross-family reviews & panels:** Always use `craze` (`craze resolve`, `craze review`) for independent cross-family plan panels and commit/branch correctness reviews so another model family checks your work.
- **Optional user-directed `craze` subagents:** If the user explicitly asks you to run an implementation or research task on a specific external model through `craze new`, **always query live routing first** (`craze resolve` or `craze models` — never hardcode stale model IDs), target the specific provider the user named, and **stop and ask the user** if the requested model is unavailable rather than silently substituting a different model.

---

## Phase 0 — Conventions & Scope

1. Read `CLAUDE.md`, then `AGENTS.md`, for every repository in scope to derive:
   - Exact per-commit gate commands (lint, test, race, build, CLI/integration, docs).
   - Hidden CI contract tests, build/tooling quirks, and off-limits directories.
2. **Plan storage:** Store one canonical plan outside the repos at `~/.claude/plans/<primary-repo>/NNN-<slug>.md` (next free `NNN`), with artifacts and reviews in `~/.claude/plans/<primary-repo>/NNN-<slug>/` (honor an in-repo convention only if `CLAUDE.md`/`AGENTS.md` mandates it). Multi-repo work gets one plan under the primary repo and one branch/PR per changed repo.
3. Read [references/plan.md](references/plan.md), [references/panel.md](references/panel.md), [references/simplify.md](references/simplify.md), and [references/gated-commit.md](references/gated-commit.md).

## Phase 1 — Discovery (Read-Only)

- Fan out parallel read-only subagents (fast/mid-tier models), one per workstream or subsystem.
- Read load-bearing files directly yourself so no plan claim is second-hand.
- Ground every claim with a verified `file:line` reference.
- Verify external CLI flags, schemas, or APIs with live checks rather than guessing.
- If a visual or UX decision is in scope, gather concrete visual evidence now so the plan pins it instead of deferring it.

## Phase 2 — Author the Standalone Plan

Write `~/.claude/plans/<repo>/NNN-<slug>.md` following [references/plan.md](references/plan.md): all 9 required sections, PINNED design decisions (with rejected alternatives), standalone milestones (`M1..Mn`) with gate / tier / `simplify` / `review` marks, file map, acceptance criteria, and verification plan.

## Phase 3 — 3-Seat Cross-Family Panel Review

Execute [references/panel.md](references/panel.md) against the plan (`opus`, `neon`, `sol` routed via `craze resolve --role panel --json` + `craze review --criteria plan`, plus a native read-only seat for your own family):
- Archive every seat's review under `~/.claude/plans/<repo>/NNN-<slug>/reviews/`.
- Honor quorum strictly: `≥ 2/3` = panel-reviewed; `1/3` = record `degraded panel (1/3)` and warn the user; `0/3` = stop, never self-review as a panel pass.
- Incorporate valid findings into `Rev 2` of the plan and record panel corrections in the header.
- Any material mid-flight re-plan must go back through the panel before resuming implementation.

## Phase 3b — Pause for Owner Confirmation

Unless the brief explicitly says to run straight through, **stop after the panel** and hand back:
1. Canonical plan path and concise summary of panel corrections.
2. Any remaining owner decisions (with your recommendation and rationale).
3. Execution & merge policy confirmation:
   - Who should execute (this session vs a fresh session with a ready-to-paste `/gauntlet <plan-path>` kickoff prompt) and model tier split.
   - PR merge policy: **leave PR open for owner review** (default) vs **auto-merge once CI is green**. Record the owner's answer in the plan header; Phase 6 strictly obeys it.

## Phase 4 — Implementation (Gated Milestones)

Per changed repo, create one feature branch (`feature/plan-NNN-<slug>`).

For each milestone `M1..Mn`:
1. Implement directly or spawn a writable subagent with the milestone spec as its brief (**subagents never commit**).
   - **Never run two writable implementers in one shared working tree.** Parallel implementers must each run in an isolated worktree/branch and hand back a binary patch (`git add -N .` then `git diff HEAD --binary --output='<artifact-dir>/<unit>.patch'`, avoiding shell constructs that worktree sandboxes reject).
   - Instruct every implementer to run gates **synchronously, in the foreground, and unpiped**, reporting every target's exit code.
2. Run [references/gated-commit.md](references/gated-commit.md) inline using the milestone's `simplify` and `review` marks:
   - Full unpiped per-commit gate (including docs build when docs changed).
   - Optional [references/simplify.md](references/simplify.md) pass when marked `simplify: yes`.
   - External review following the quota-aware default chain in [references/gated-commit.md](references/gated-commit.md) (overridable per plan): `craze review --target sol` (or `--target astra` sparingly on genuinely high-risk milestones) → `coderabbit review --agent` → cross-family `craze review` (`opus`/`neon`, avoiding `grok` unless specified) → complexity-scaled internal self-review.
   - Address every valid finding, re-run the full gate after any edit, and commit with review dispositions recorded in the commit message.
3. **Flakes outside plan scope:** If an unrelated test flakes under host load, verify it cleanly in isolation (or under CPU stress such as `systemd-run --user --scope -p CPUQuota=5% <cmd>`) before assuming a regression; never edit another active session's code unasked.
4. **Nothing is pushed until every commit has review coverage** (`review: <model>`, `review: pending (batch ...)`, `review: skipped (docs-only)`, or recorded `review: self`).

Before pushing, per repo:
- Run a **whole-branch simplify** pass if the plan called for one.
- Run a **cross-family final branch review** (`craze review --changes-since <merge-base>`) when the PR has multiple commits touching shared or security-sensitive surfaces (using two external families for high-risk work).

## Phase 5 — Verification Record (`§ Verified`)

Append `## § Verified` to the canonical plan recording:
- Every automated gate run and pass count
- Real end-to-end / manual checks performed and artifact paths
- Honest statement of any unexercised paths or environment limits

Do not commit scratch verification artifacts into the repo unless `CLAUDE.md` specifies an in-repo location.

## Phase 6 — Ship

Per changed repo:
1. **Push & open PR:** Write a durable PR body covering what changed per workstream, verification summary, security/privacy/dependency impact, accepted risks, and the plan inside a collapsible `<details>` block (excerpt cleanly if the plan would push the body near GitHub's 65,536-character cap; use `gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@<file>` for later edits).
2. **Watch CI & bot reviews:** Run `gh pr checks <num> --watch --fail-fast` (resuming without `--fail-fast` if only an informational bot check tripped; apply the 1-rerun circuit breaker for flakes). Fetch inline bot comments via `gh api --paginate repos/{owner}/{repo}/pulls/<n>/comments`, address valid findings (re-gating and replying on root comment IDs), and never block indefinitely on a rate-limited bot.
3. **Obey recorded merge policy:** Auto-merge only if the plan header explicitly authorized it (choosing `--merge` vs `--squash` automatically from commit history); otherwise leave the PR open for owner merge.
4. **Never release or deploy** unless the brief explicitly asks for it.

## Final Status Update

Lead with the outcome (PR URLs + open/merged state), followed by what shipped per workstream, key decisions made during execution, review findings & dispositions, and explicit follow-ups.

## Anti-Rationalization Table

| Temptation | Reality — Do This Instead |
|---|---|
| "The plan is straightforward, let's skip the panel review and start coding." | Every gauntlet plan goes through the 3-seat panel (`≥ 2/3` quorum). Panels consistently catch hidden contracts and edge cases before code is written. |
| "Let's pipe `make test \| tail -40` so the log is tidy." | Piping hides non-zero exit codes. Always run gate commands synchronously and unpiped. |
| "It was only a tiny review-fix edit, the previous full gate still counts." | Tiny review edits routinely break formatting, lint, or edge-case assertions. Re-run the full gate after every edit. |
| "A requested external model wasn't listed, I'll quietly swap in another one." | Never silently substitute when the user asked for a specific model. Query live `craze resolve` / `craze models` and ask the user if unavailable. |
| "CI is green, let me merge the PR to finish up." | Never merge unless the recorded merge policy explicitly authorizes auto-merge. Default is leave open for owner merge. |
