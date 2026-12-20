---
name: cli-skills
description: Shared convention for embedding and installing CLI-shipped agent skills into ~/.agents/skills/<name>/ with per-skill ~/.claude/skills/<name> symlinks. Use when adding or updating a `<cli> skill install` subcommand or implementing safe user-scope skill discovery in a CLI tool.
---

# CLI-Shipped Skills Convention

This skill defines the shared architecture for CLI tools that ship their own agent skill(s) (e.g., `craze skill install`, `roostctl skill install`, `parcel skill install`, `prox skill install`, `strix skill install`, `codelens skill install`). Following one contract across CLIs keeps every agent — **Codex**, **Grok/Cursor**, **Antigravity (`agy`)**, **Craze**, and **Claude Code** — discovering the same single copy on disk without duplicates, version drift, or destructive installs.

## 1. Canonical On-Disk Layout

- **Canonical directory (real files):**
  - User scope (default): `~/.agents/skills/<skill-name>/`
  - Project scope (`--project`): `./.agents/skills/<skill-name>/`
- **Claude Code compatibility link (per-skill relative symlink):**
  - User scope (default): `<claude-dir>/skills/<skill-name>` -> relative symlink to canonical directory (e.g., `../../.agents/skills/<skill-name>`), where `<claude-dir>` is `$CLAUDE_CONFIG_DIR` when set (refuse non-UTF-8 rather than silently falling back) else `~/.claude`. Create missing `<claude-dir>/skills` by default so Claude Code discovers the skill immediately.
  - Project scope (`--project`): **no** `./.claude/skills/<skill-name>` symlink by default; opt in with `--claude`.
  - Never symlink the parent directory `<claude-dir>/skills` itself — always use a **per-skill** symlink so unrelated Claude Code skills stay untouched.
- **Ownership marker:** Write a small managed marker file inside the canonical directory (e.g., `.<cli>-managed` containing `managed by <cli> skill install (<version>)\n`) so future upgrades distinguish CLI-managed installs from hand-edited user skills. Ignore macOS `.DS_Store` when checking managed directories and drop it on replacement.

## 2. Standard Subcommand & Flags

Expose `<cli> skill` (bare command prints help and exits `0`; unknown subcommand exits `2` without echoing arbitrary tokens) and `<cli> skill install`:

| Flag | Behavior |
|---|---|
| *(default)* | User scope: write `~/.agents/skills/<name>/` and create relative symlink `~/.claude/skills/<name>`. |
| `--no-claude` | Skip creating or touching `~/.claude/skills/<name>`. |
| `--project` | Project scope: write `./.agents/skills/<name>/` only (no `./.claude/skills/<name>` symlink by default). |
| `--claude` | With `--project`, also create `./.claude/skills/<name>`. Mutually exclusive with `--no-claude` (exit `2`). |
| `--force` | Replace an unmanaged directory, file, or foreign symlink at either destination. Never follows a symlink to delete its target. |
| `--json` | Emit one structured JSON object on stdout (and structured error JSON on failure). |

### JSON Output Shape

```json
{
  "skill": "<name>",
  "version": "<cli-version>",
  "scope": "user",
  "status": "installed",
  "dir": "/abs/path/to/.agents/skills/<name>",
  "link": "/abs/path/to/.claude/skills/<name>",
  "target": "../../.agents/skills/<name>",
  "files": ["SKILL.md"],
  "note": "optional advisory message"
}
```

- `status`: `"installed"` (fresh), `"updated"` (content or link changed), or `"unchanged"` (idempotent no-op).
- `link` and `target` are omitted when `--no-claude` or `--project` (without `--claude`) is active.
- `note` is optional (e.g., one-line advisory when an equivalent Claude Code plugin is also enabled).
- **Multi-skill CLIs** (e.g., `codelens`, `nocturn`) wrap the per-skill objects above in `{"skills": [ ... ], "note": "optional advisory"}` so each skill reports its own `status`, `dir`, `link`, and `files` cleanly while sharing one top-level advisory note.

## 3. Embedding the Skill in the Binary

- Embed the skill directory directly from the repository root (`skills/<name>/`) into the binary at build time (e.g., Go `//go:embed skills/<name>`, Rust `include_dir!`, etc.) so there is **one source of truth** shared by the CLI installer, `npx skills`, and any Claude Code plugin manifest.
- Add a unit test asserting `SKILL.md` is embedded, non-empty, and has valid frontmatter (`name` matches `<name>`, `description` <= 1024 chars).
- Keep the skill self-contained (all referenced files live inside `skills/<name>/`).

## 4. Safety, Atomicity & Rollback Invariants

Implement installation in four strict phases — **pre-flight everything before mutating disk**:

1. **Parent & overlap pre-flight:**
   - Reject non-directory parents (`.agents`, `.agents/skills`, `.claude`, `.claude/skills`).
   - Under `--project`, **reject symlinked parents** (`.agents`, `.agents/skills`, `.claude`, `.claude/skills`) and confine writes with `os.Root` / `openat` + `O_NOFOLLOW` so installing in an untrusted repo can never write outside the checkout.
   - Under user scope, allow dotfiles-symlinked parents (e.g., `~/.claude -> ~/dotfiles/.claude` or `$CLAUDE_CONFIG_DIR`), compute the symlink target relative to the **physical** resolved parent (`filepath.Rel(realLinkParent, realCanon)`), and verify the resulting link resolves to `canonDir`.
   - **Refuse aliased or nested destinations even under `--force`:** check both `os.SameFile` on parent directories and physical slot containment (without following an existing leaf symlink at `linkPath`!) so `~/.claude/skills -> ~/.agents/skills` or `~/.claude/skills -> ~/.agents/skills/<name>` never deletes the canonical skill.
2. **Destination ownership pre-flight:**
   - Canonical dir: if missing → fresh install. If existing dir with managed marker and only expected files (ignoring `.DS_Store`) → managed (check byte-for-byte equality for `"unchanged"`). If unmanaged dir, extra files, unmarked hand-edited `SKILL.md`, regular file, or symlink → **refuse without `--force`**. Under `--force`, tolerate unreadable/oversized unmanaged files when replacing.
   - Claude link (when enabled): if missing → fresh link. If symlink resolving to managed `canonDir` → valid existing. If dangling symlink whose target matches `canonDir`'s physical slot → treat as recoverable managed link (recreate without requiring `--force`). Otherwise (real dir, file, or foreign symlink) → **refuse without `--force`**.
3. **Staging & two-destination rollback:**
   - Stage new canonical files in a `0700` temp directory in the **physical parent of `skills/`** (e.g., `~/.agents/.<cli>-install-*`, same filesystem to guarantee atomic `rename` without `EXDEV` and outside `skills/` so concurrent scanners never see half-written skills; if `skills/` is on a separate mount, fall back to a private staging dir on `skills/`'s filesystem).
   - Move existing destinations aside to backup sibling names in the same physical parent before renaming staged entries into place (preferring pinned directory FDs / `renameat`).
   - **Post-move TOCTOU recheck:** before deleting a moved-aside managed backup during refresh (without `--force`), re-verify it gained no unexpected files between pre-flight and rename; if a concurrent addition appeared, roll back and preserve it rather than deleting user data. Similarly, during rollback verify the entry moved out of the live slot matches the staged identity before deleting staged files so a concurrent replacement is never deleted.
   - If Step 3 (link creation/swap/verification) fails after `canonDir` moved, roll back **both** destinations (all skills in a multi-skill set) and surface any rollback error + backup path explicitly — never discard restore failures silently.
   - Delete backups only after all destinations succeed.
4. **Plugin overlap advisory (optional, for CLIs that also ship a Claude Code plugin):**
   - In user scope when creating the Claude link, check `<claude-dir>/settings.json` (following dotfiles symlinks safely with `O_NONBLOCK` + regular-file + size cap). If the CLI's Claude Code plugin is enabled, still complete the install and emit a one-line note recommending removing the symlink (and passing `--no-claude` in the future) or uninstalling the plugin to avoid duplicate `/<name>` and `/<cli>:<name>` entries.

## 5. Safe User-Scope Discovery Rules (for Agent Harnesses / CLIs)

When a tool discovers skills from disk:
- Scan user `~/.agents/skills/<name>/SKILL.md` (flat one-level layout) alongside `~/.claude/skills/` (with distinct-directory name collisions resolving in favor of `~/.claude/skills/`).
- Under **user** skill roots (including dotfiles-symlinked `~/.agents/skills` or `~/.claude/skills` roots), follow **top-level** symlinked skill directories (`depth == 0`) to read their direct regular `SKILL.md`:
  - Deduplicate by inode (`os.SameFile`) so `~/.claude/skills/<name>` -> `~/.agents/skills/<name>` appears **once** and spends one file-budget slot.
  - Reject dangling links, symlink loops, non-directory targets, nested symlinks (`depth > 0`), symlinked `SKILL.md` files, and project-level symlinks.
  - Pin directory opens with `Lstat` + `O_NOFOLLOW | O_NONBLOCK` + `os.SameFile` so FIFOs or intra-root symlink races cannot block or escape.
  - Preserve tool-specific cache exclusions by directory identity (`os.SameFile`), e.g., excluding `~/.claude/skills/synced` and `~/.cursor/plugins`.

## 6. Required Tests & Docs

Every CLI implementing this convention should ship:
1. Unit tests covering: fresh user install, idempotent `unchanged` re-run, content upgrade, `--no-claude`, `--project`, `--project --claude`, `--claude --no-claude` exit `2`, unmanaged dir/file/foreign-symlink refusal + `--force` replacement, dotfiles-symlinked `~/.claude`, aliased & nested destination overlap refusal even with `--force`, `--project` symlink-parent refusal, dangling managed link recovery, two-destination rollback, and zero temp leftovers.
2. Process-level CLI tests verifying exit codes, JSON keys, and (for agent hosts) end-to-end discovery deduplication.
3. CLI reference documentation covering every flag, exit code, JSON field, and post-upgrade refresh workflow.
