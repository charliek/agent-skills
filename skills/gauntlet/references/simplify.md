# Simplify Procedure (Inline Reference)

Use mid-tier / fast-capable models (never waste frontier budget on mechanical cleanup).

1. **Skip vs run:** Run on new core interfaces/abstractions, substantial branching logic, repeated code, or whole-branch pre-PR passes. Skip on small mechanical edits, moves/renames, pure deletions, docs/config/test-only diffs, or straightforward pattern-following.
2. **Three parallel read-only reviewers:** Spawn three read-only subagents with the diff + pinned design decisions (so mandated behavior is not "simplified away"):
   - **Quality:** dead code, one-off wrapper indirection, swallowed errors, weak type escapes, derived-state duplication.
   - **Performance:** blocking I/O on hot paths, uncached repeated work, quadratic loops, chatty tight-loop logging.
   - **Reuse:** existing repo helpers or intra-diff duplication that should be shared.
3. **One sequential fixer:** Apply only accepted, in-scope findings in a single pass; skip speculative refactors and list notable deferred items.
4. **Re-gate:** Run the relevant lint/test/build gate synchronously and unpiped after edits.
