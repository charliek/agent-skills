# Gated-Commit Procedure (Inline Reference)

Take uncommitted changes through: **unpiped gate** → **optional simplify** → **external review via `craze review`** → **dispositions & re-gate** → **one clean commit**.

1. **Gate:** Run the repo's documented per-commit gate (`CLAUDE.md` / `AGENTS.md` + any relevant CI checks) synchronously and **unpiped**. Fix failures in code; never weaken tests or apply `--unsafe` autofixes.
2. **Simplify:** Honor the milestone's `simplify: yes|no` mark (adjust if scope shifted and note why). Re-run the relevant gate subset after edits.
3. **Review (defaults; plan may override):**
   - Docs-only diff → skip external review and record `review: skipped (docs-only)`.
   - Batched routine milestone (not final in batch) → commit after gate with `review: pending (batch M...)`.
   - **Primary:** `craze review --target sol --changes-since <HEAD-or-batch-base> --out '<artifact-dir>/reviews/<unit>.md' "<spec + failure modes>"`. Use `--target astra` **sparingly** — only for genuinely high-risk milestones (concurrency, security/symlinks, data integrity, money, migrations, wire protocols).
   - **Backup 1 (Codex quota/failure):** `coderabbit review --agent --uncommitted --include-untracked` (or `--base-commit <batch-base>` for batches). Never retry a rate-limited Codex target.
   - **Backup 2 (CodeRabbit unavailable):** Cross-family `craze review` (`--target opus` or `--target neon` — never your own family, and never `grok` unless the plan explicitly requests it).
   - **Backup 3 (last resort):** Complexity-scaled internal self-review (high-effort pass / `/code-review` on complex or high-risk diffs), recorded as `review: self (<reason>)`.
   - Exit != 0, empty output, or timeout = **"no review"**, never "no findings".
4. **Dispositions & Re-Gate:** Fix every valid finding or record why skipped (never drop silently; check fixes against pinned decisions). Re-run the full unpiped gate after any edit.
5. **Commit:** Stage explicit files (no blind `git add -A`), record dispositions and `review: ...` trailer in the commit message. Do not push until all commits have coverage.
