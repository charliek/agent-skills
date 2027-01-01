# agent-skills

Cross-agent software engineering skills designed to install once into `~/.agents/skills/` and work across **Claude Code**, **Codex**, **Antigravity (`agy`)**, **Cursor**, and **Craze** native sessions.

## Install

### Recommended (cross-agent canonical install)

Install once globally into `~/.agents/skills/` (and symlink per-skill into `~/.claude/skills/` for Claude Code):

```bash
npx skills add charliek/agent-skills -g
```

**Antigravity (`agy`)**, **Codex**, **Grok**, and **Craze** all discover `~/.agents/skills/*/SKILL.md` natively — no extra `skills.json` config is needed. (Only create `~/.gemini/config/skills.json` if you keep additional skills in a non-standard directory.)

Most of these skills are manual-only: they run when you call them (`/release`, or `$release` in Codex), never because an agent decided to. Codex needs `agents/openai.yaml` beside `SKILL.md` for that, and `scripts/validate.py` checks that the two agree.

### Alternative: Claude Code plugin marketplace

This repository is also a valid Claude Code plugin:

```text
/plugin marketplace add charliek/agent-skills
/plugin install agent-skills@agent-skills
```

> Avoid enabling both the Claude Code plugin and `~/.claude/skills/<name>` symlinks for the same skills at the same time to prevent duplicate slash commands.

## Skills

### End-to-end & Planning
- **`gauntlet`** — Full plan-to-PR workflow: discovery, panel-reviewed plan, pause to confirm execution, gated milestone commits, verification record, and PR watched to green.
- **`gauntlet-html`** — Visual Parcel edition of `gauntlet`: publishes a rich, high-contrast Nord Light/Dark HTML decision brief (diagrams + content first, interactive Q&A last with `window.parcel.data` persistence) and updates the same Parcel URL to a Stage 2 Shipped Recap when done.
- **`ask-panel`** — Author or harden a standalone plan through a 3-seat cross-family model panel (`opus`, `neon`, `sol`) routed via `craze`.
- **`discovery`** — Structured read-only codebase/ecosystem investigation published as a multi-page visual Parcel brief.

### Code Quality & Commits
- **`gated-commit`** — Run the repo's unpiped per-commit gate, optional simplify pass, and quota-aware external review (`sol`/`astra` → `coderabbit-review` → cross-family → self) before committing.
- **`coderabbit-review`** — CLI-only CodeRabbit code review (`coderabbit review --agent`) with NDJSON/`review_skipped` handling and zero collision with built-in `/code-review`.
- **`simplify`** — Scoped 3-seat parallel complexity, performance, and reuse review with a single focused fixer pass.
- **`retro`** — Post-session retrospective that turns friction, surprises, and bugs into concrete updates to skills, `CLAUDE.md`, or tooling.

### GitHub, Releases & Conventions
- **`watch-pr`** — Watch PR CI checks and bot reviews to green with circuit-breaker flake handling and inline thread replies.
- **`merge-pr`** — Verify green CI, automatically choose `--merge` vs `--squash` from commit history, merge, delete branch, and sync local default branch.
- **`release`** — Cut a two-commit + annotated-tag semver release via `scripts/release/update-version.sh`, or bootstrap a repo onto the release convention when asked.
- **`deploy-build`** — Create a `vYYYY.MM.DD[.N]` date-based release tag and changelog entry for tag-triggered Docker/deploy workflows.
- **`cli-skills`** — Shared convention for shipping, installing, reporting and removing CLI-embedded skills in `~/.agents/skills/<name>/` with per-skill `~/.claude/skills/<name>` symlinks.

## Layout

- `skills/<name>/SKILL.md` — Promoted, self-contained skills (each bundles its own `references/` so individual installation under `~/.agents/skills/<name>/` never depends on parent directories).
- `in-progress/` — Incubating skills not yet published to `skills/`.
- `.claude-plugin/` — Claude Code plugin and marketplace manifests.
- `scripts/validate.py` — CI validator for frontmatter, manual-only marks, links, manifests, and hygiene.

## Validation

```bash
python3 scripts/validate.py
```
