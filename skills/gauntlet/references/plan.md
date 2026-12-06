# Plan House Style

A plan written to this shape is standalone: a fresh session (or `/gauntlet` / `/gauntlet-html`) can execute it without conversation history.

## Canonical Write Location

- Store plans outside the repository at `~/.claude/plans/<repo>/NNN-<slug>.md` (next free 3-digit `NNN`).
- Store supporting artifacts, panel reviews, and verification notes in the sibling folder `~/.claude/plans/<repo>/NNN-<slug>/` (e.g., `reviews/opus-rev1.md`, `reviews/sol-rev1.md`, `reviews/neon-rev1.md`).
- For multi-repo scopes, file one plan under the primary repo key and group workstreams/acceptance criteria per repo (one branch and PR per changed repo).
- Honor an explicit in-repo plan location only when `CLAUDE.md` or `AGENTS.md` requires one.

## Discovery Before Writing

1. Read `CLAUDE.md`, then `AGENTS.md` for every repo in scope.
2. Run parallel read-only subagents to inspect load-bearing files and existing tests/contracts.
3. Back every codebase claim with a verified `file:line` reference.
4. Verify external CLI flags, APIs, or schemas with real checks rather than guessing.
5. If a visual or UX decision is in scope, gather visual evidence upfront so the plan pins it.

## Required Sections

1. **Problem / Motivation** — why this change is needed now.
2. **Current State** — verified this session with `file:line` references.
3. **Design Decisions (PINNED)** — one subsection per workstream; alternatives considered and why they lost. Avoid "decide during implementation" for anything user-visible or test-shaping.
4. **Deviations / Non-Goals** — what is explicitly out of scope.
5. **Work Breakdown** — standalone milestones (`M1..Mn`, see below).
6. **File Map** — exact files to create, modify, or delete.
7. **Acceptance Criteria** — measurable exit criteria mapped 1:1 to workstreams.
8. **Verification Plan** — what to check beyond automated unit tests and with what tooling.
9. **Risks, Open Items & Future Work** — explicit follow-ups and known limits.

## Standalone Milestones (`M1..Mn`)

A milestone is a coherent, reviewable unit that builds cleanly, passes the repo's per-commit gate, and updates tests and docs alongside code.

- **Prefer fewer, meaningful milestones** over many tiny scaffolding commits that multiply gate and review overhead.
- Each milestone specifies:
  - **Gate:** exact unpiped commands that must pass.
  - **Implementer tier:** fast/mid-tier model for mechanical work; strong reasoning model for subtle/judgment-heavy code.
  - **`simplify: yes|no`** with a one-line reason (plus whether a whole-branch pass before the PR is warranted).
  - **`review:` tier and batching (defaults, overridable per plan):** `sol` (routine, may batch small consecutive milestones as `batch M3–M5`) or `astra` (**sparingly**, only for genuinely high-risk milestones — concurrency, security/symlinks, data integrity, money, migrations, wire protocols — always standing alone). When Codex quota is exhausted, fallback is `coderabbit` CLI → cross-family `opus`/`neon` → complexity-scaled internal self-review (avoiding `grok` for code review unless explicitly requested).
