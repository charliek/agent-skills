# Gated-Commit Procedure (Inline Reference)

Take uncommitted changes through: **unpiped gate** → **optional simplify** → **external review via `craze review`** → **dispositions & re-gate** → **one clean commit**.

1. **Gate:** Run the repo's documented per-commit gate (`CLAUDE.md` / `AGENTS.md` + any relevant CI checks) synchronously and **unpiped**. Fix failures in code; never weaken tests or apply `--unsafe` autofixes.
2. **Simplify:** Honor the milestone's `simplify: yes|no` mark (adjust if scope shifted and note why). Re-run the relevant gate subset after edits.
3. **Review:**
   - Docs-only diff → skip external review and record `review: skipped (docs-only)`.
   - Batched routine milestone (not final in batch) → commit after gate with `review: pending (batch M...)`.
   - Standalone or batch-closing milestone → run `craze review --role review --changes-since <HEAD-or-batch-base> --out '<artifact-dir>/reviews/<unit>.md' "<spec + failure modes>"`. For high-risk milestones (concurrency, security/symlinks, data integrity, money, migrations, wire protocols), target `--target astra` or an explicit cross-family strong reviewer.
   - Exit != 0, empty output, or timeout = **"no review"**, never "no findings". Take at most one cross-family fallback (never retry a rate-limited target); self-review only if every external route fails, recording `review: self (<reason>)`.
4. **Dispositions & Re-Gate:** Fix every valid finding or record why skipped (never drop silently; check fixes against pinned decisions). Re-run the full unpiped gate after any edit.
5. **Commit:** Stage explicit files (no blind `git add -A`), record dispositions and `review: ...` trailer in the commit message. Do not push until all commits have coverage.
