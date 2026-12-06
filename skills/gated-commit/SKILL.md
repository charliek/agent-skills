---
name: gated-commit
description: Take uncommitted working-tree changes through the repo's unpiped per-commit gate, optional simplify pass, and external cross-family review via craze review before creating one clean commit.
argument-hint: "[commit context, plan unit, simplify/review marks]"
disable-model-invocation: true
---

# Gated Commit

Take current uncommitted changes through: **per-commit gate** → **optional simplify** → **external correctness review (`craze review`)** → **dispositions** → **one commit**. Do not push unless the user or calling workflow says to.

`$ARGUMENTS` describes the commit context (inside a gauntlet, the plan unit plus its `simplify` and `review` marks). If empty, derive context from the diff.

## 1. Discover the Gate

1. Read `CLAUDE.md`, then `AGENTS.md`, for the repo's per-commit gate (lint / test / build / docs).
2. If neither defines a gate, derive it from `Makefile`, `package.json`, `Cargo.toml`, `pyproject.toml`, or `.github/workflows/` and state which commands you chose.
3. Also inspect `.github/workflows/` for feature-gated, cross-OS, or docs checks that local shortcuts sometimes omit, and include any covering the touched files.

## 2. Run the Gate Synchronously and Unpiped

- Run every gate command in the foreground, **unpiped** — never pipe through `| tail`, `| grep`, or `| head` (pipes mask the left-hand command's exit status).
- Fix failures in the diff's own code; never weaken tests or apply `--unsafe` linter autofixes.
- For test-bearing diffs: rebuild binaries before running CLI/integration tests, and verify every new or converted functional test with a quick negative control when practical (confirm the assertion actually fails when the invariant is broken).

## 3. Simplify (When It Earns Its Cost)

- Inside a gauntlet, follow the plan unit's `simplify: yes|no` mark (adjust if the diff turned out meaningfully bigger or smaller, and note why in the commit message).
- Standalone, run a scoped simplify pass (quality / performance / reuse, mid-tier models) when the diff introduces a new core interface/abstraction, substantial new branching logic, or repeated code; skip for small, mechanical, docs-only, config-only, or test-only changes.
- Re-run the relevant gate commands after any simplify edits.

## 4. Scope the Review: Single Commit or Batch

Every commit needs review coverage before pushing:
- **Per commit** is the default standalone.
- **Batching (inside a gauntlet):** Small consecutive routine units may share one closing review (`review: sol, batch U3–U5`). Earlier units land after passing the gate with `review: pending (batch U3–U5)`. The closing unit runs `craze review --changes-since <batch-base-sha>` and records `review: <model> (covers U3–U5)`.
- **High-risk units stand alone:** Concurrency/ordering, security/auth, symlinks/filesystem safety, data integrity, money, migrations, or wire protocols are never batched.
- **Docs-only diffs:** Skip simplify and external review and record `review: skipped (docs-only)` in the commit message.

## 5. External Correctness Review (Quota-Aware Default Chain)

Treat this chain as the **default** — if the active plan overrides reviewers for a unit, follow the plan.

1. **Primary — Codex via `craze review`:**
   - **Routine commits / batches:** `craze review --target sol` (targets `gpt-6.2-sol` directly so an exhausted Codex quota fails fast without burning extra retries).
   - **High-risk commits (use sparingly):** `craze review --target astra` **only** for genuinely high-risk surfaces (concurrency/ordering, auth/security, symlinks/filesystem safety, data integrity, money, migrations, wire protocols) — keep `astra` rare to preserve Codex quota.
   ```bash
   craze review --target sol --changes-since HEAD --out /tmp/commit-review.md \
     "Correctness review for <context>. Focus on edge cases, failure modes, and spec compliance. Report file:line findings or confirm no issues."
   ```
   - For a batch-closing review, pass `--changes-since <batch-base-sha>`.
   - Inside a gauntlet, save `--out` inside `~/.claude/plans/<repo>/<NNN>-<slug>/reviews/<unit>.md`.
   - If you are running *from* Codex itself (same maker family), skip `sol`/`astra` and start at Backup 1/2 below.

2. **Backup 1 (when Codex is out of quota or fails) — CodeRabbit CLI (`/coderabbit-review`):**
   Never retry a rate-limited/quota-exhausted Codex target. Fall back immediately to `coderabbit` CLI (following the CLI/NDJSON rules in `/coderabbit-review`):
   ```bash
   # Single uncommitted unit:
   coderabbit review --agent --uncommitted --include-untracked
   # Batch or branch review:
   coderabbit review --agent --base-commit <batch-base-sha> --include-untracked
   ```
   Pass `--context <path>` (or `-c <instructions>.md`) when extra spec/plan context helps. Remember: `--agent` emits NDJSON with heartbeats, and `status: review_skipped` with 0 findings means **no review ran** (never "clean"). Record `review: coderabbit-cli (codex quota)` in the commit trailer.

3. **Backup 2 (when both Codex and CodeRabbit are unavailable) — Cross-Family `craze review`:**
   Run one cross-family reviewer from another available subscription family (`--target opus` or `--target neon` — never your own caller family, and **never `grok` for code review unless explicitly specified in the plan**). Run `craze resolve --role review --json` if unsure which non-Codex family is available.

4. **Backup 3 (last resort) — Complexity-Scaled Internal Self-Review:**
   If every external route fails, run a structured internal read-only self-review scaled to diff complexity (high-effort deep pass — e.g., Claude Code's `/code-review` up to high effort — for complex or high-risk changes; focused pass for routine changes), citing checked `file:line` ranges, and record `review: self (<reason>)`.

5. **Strict failure semantics:**
   - Exit != 0, empty output, or timeout = **"no review"**, NEVER "no findings".
   - Never commit with neither an external review nor a recorded self-review.

## 6. Dispositions & Re-Gate

- For every finding: **fix it**, or record **why it was skipped** (pre-existing, deliberate pinned decision, out-of-scope nit). Never silently drop a finding.
- Check proposed reviewer fixes against pinned design decisions before applying them.
- Before deleting or renaming shared symbols or test helpers, grep for all importers across the repo.
- If you edited files in response to review findings, re-run the full unpiped gate before committing.

## 7. Commit

Create one clean commit with:
- Clear subject + concise body explaining what changed and why.
- One line summarizing notable review findings and dispositions.
- Trailer line: `review: <provider/model>` (or `review: <model> (covers U...)`, `review: pending (batch ...)`, `review: skipped (docs-only)`, or `review: self (<reason>)`).
- Optional `simplify:` line when a simplify pass ran or a planned one was skipped.

Stage explicit paths (avoid blind `git add -A` so stray untracked files are never swept in).

## Anti-Rationalization Table

| Temptation | Reality — Do This Instead |
|---|---|
| "Let me pipe `make test \| tail -30` so the output is shorter." | Piping masks the test command's exit code. Run the gate unpiped every time. |
| "It's just a tiny 5-line fix after review, I don't need to re-run the gate." | Review fixes are the #1 source of silly regressions and lint breaks. Re-run the full gate after any edit. |
| "`craze review` timed out / returned empty — probably means it looks good." | Empty or failed review = **no review**, never "no findings". Take one cross-family fallback or record an explicit self-review. |
| "Let me just run a review on my own model family since it's faster." | Same-family review shares blind spots. Use `craze review --role review` so a different provider family checks your work. |
| "I'll push now and review all the commits together later." | Nothing gets pushed without review coverage on every commit. |
