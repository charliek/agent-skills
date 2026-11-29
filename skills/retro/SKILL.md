---
name: retro
description: Run a focused post-session retrospective to extract concrete lessons from bugs, tooling friction, review catches, and workflow snags, then propose targeted updates to skills, CLAUDE.md, or project docs.
argument-hint: "[optional focus area or session topic]"
disable-model-invocation: true
---

# Session Retrospective

Turn what just happened in this session into durable improvements so the same mistake, detour, or surprise never happens twice.

## 1. Gather Evidence from the Session

Review what actually occurred (no generic platitudes — cite concrete commands, error messages, review findings, and file paths):

1. **What worked well** — workflows, tools, reviews, or decomposition choices that saved time or caught real issues.
2. **Bugs & review catches** — defects caught by tests, linters, or external reviewers (`craze review`, CI, bots). Ask *why* each slipped past the first pass and what check or rule would have caught it earlier.
3. **Tooling & CLI friction** — wrong flags, undocumented constraints, slow loops, flaky tests, environment gotchas, or harness quirks.
4. **Process & communication snags** — places where scope was ambiguous, too much or too little was asked upfront, or a pause/handoff could have been cleaner.

## 2. Classify Each Lesson by Destination

Only keep lessons that are **actionable and durable** (skip one-off typos):

| Destination | Belongs Here |
|---|---|
| **Repo `CLAUDE.md` / `AGENTS.md`** | Repo-specific invariants, hidden CI contract tests, build/lint commands, directory hazards. |
| **A specific skill (`skills/<name>/SKILL.md`)** | Cross-repo workflow improvements, better defaults, missing guardrails, anti-rationalization entries. |
| **Tooling / docs / issue** | Real product bugs or missing CLI ergonomics worth filing or fixing in a follow-up PR. |
| **Nowhere (drop it)** | One-off context that won't recur. |

## 3. Propose Concrete Edits

Present a concise summary grouped by destination:
- What happened (1 sentence with evidence)
- Proposed concrete change (exact file + bullet/rule to add or edit)

Keep additions **minimal and crisp** — every line added to `CLAUDE.md` or a skill costs context on every future run. Prefer tightening or replacing an existing line over appending a new paragraph.

## 4. Apply Approved Changes

- If the user asked to apply retro updates directly (or confirms your proposed edits), make the edits cleanly, verify with the repo's validator/tests (`scripts/validate.py`, `make docs`, etc.), and summarize what changed.
- Never silently commit or push retro edits unless the user asked you to.
