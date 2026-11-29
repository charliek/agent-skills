---
name: simplify
description: Scoped complexity, performance, and reuse review of recent changes using three parallel read-only reviewers and one focused fixer pass. Use after implementing non-trivial code or before opening a PR when changes span multiple modules.
argument-hint: "[scope: paths, symbols, or diff range]"
disable-model-invocation: true
---

# Simplify

Review a scoped diff for unnecessary complexity, performance traps, and missed reuse — using three parallel read-only reviewers and at most one focused fixer pass.

Use mid-tier / fast-capable models for the reviewers and fixer (avoid spending frontier reasoning budget on mechanical simplification passes).

## 1. Determine Scope

Resolve scope in this order:
1. Explicit scope in `$ARGUMENTS` (file paths, symbols, git range, or named subsystem).
2. Current uncommitted working-tree changes (`git status --short`, `git diff`, `git diff --cached`, and untracked files).
3. Files or symbols actively discussed in the current session.
4. `git show --stat --patch --no-color HEAD`.

Stay inside that scope unless reading surrounding code is required to verify an existing helper or pattern. Never disturb unrelated uncommitted work.

## 2. Skip-vs-Run Bar

Simplify pays off when a change introduces new abstractions or substantial new logic; on tiny edits it adds latency without value. Skipping is normal.

**Run when any is true:**
- Introduces a new interface, abstraction, module, or public API that other code will build on.
- Adds substantial new branching logic or state transitions.
- Repeats similar logic across multiple places in the diff or duplicates an existing helper in the repo.
- Whole-branch pass before a PR where cross-unit duplication only becomes visible across commits.

**Usually skip (report `"skipped: <reason>"` and stop):**
- Small mechanical edits, renames, moves, or pure deletions.
- Docs-only, config-only, or test-only changes.
- Tightly scoped changes following an established local pattern.

Always pass **pinned design decisions** (from the active plan or user instructions) to reviewers so they do not simplify away deliberate requirements.

## 3. Three Parallel Read-Only Reviewers

Launch three parallel read-only subagents (using your harness's native read-only/research subagent tool), each given the diff/scope and any pinned decisions:

1. **Quality:** low-information comments; single-use wrapper helpers that obscure flow; unnecessary nullable/optional proliferation; swallowed errors; premature abstraction; weak type escape hatches (`any`, unsafe casts); duplicated derived state; dead compatibility paths.
2. **Performance:** blocking work on hot paths; uncached repeated I/O or parsing; busy waits; quadratic loops or repeated allocations; N+1 queries; noisy logging in tight loops.
3. **Reuse:** existing helpers, types, or patterns elsewhere in the codebase (or within the diff itself) that this change re-implemented.

Reviewers **only report** concrete `file:line` findings with minimal suggested fixes. They never edit files.

## 4. Aggregate & Fix

- Discard speculative refactors, style churn, anything contradicting pinned decisions, or changes that require user product decisions (list any notable deferred items in the summary).
- If accepted findings exist, apply them in **one** sequential editing pass (either directly or via one focused editing subagent).
- Re-run the relevant lint/test/build gate synchronously and unpiped after applying fixes.

## 5. Report

Summarize:
- Accepted simplifications applied (`file:line`)
- Findings skipped and why
- Verification result after fixes
