---
name: cli-skills
description: Shared convention for embedding and installing CLI-shipped agent skills into ~/.agents/skills/<name>/ with per-skill ~/.claude/skills/<name> symlinks. Use when adding or updating a `<cli> skill install`, `status` or `uninstall` subcommand or implementing safe user-scope skill discovery in a CLI tool.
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
- **Ownership marker:** Write a small managed marker file `.<cli>-managed` inside the canonical directory so future upgrades distinguish CLI-managed installs from hand-edited user skills:

  ```text
  managed by <cli> skill install (<version>)
  files sha256 (<64 lowercase hex digits>)
  ```

  `<cli>` is the name of the command as typed (`roostctl`, not `roost`). The second line fingerprints what was written, so anyone can tell a hand edit without running the CLI ([Section 3](#3-what-is-installed-and-removing-it)). A CLI that also lists its file names keeps them between the two lines. Ignore macOS `.DS_Store` when checking managed directories and drop it on replacement.
- **Manual-only skills:** Codex doesn't read `disable-model-invocation`. A skill with `disable-model-invocation: true` in `SKILL.md` also ships `agents/openai.yaml` holding `policy:` / `allow_implicit_invocation: false`, and the installer writes that file like any other.

## 2. Standard Subcommand & Flags

Expose `<cli> skill` (bare command prints help and exits `0`; unknown subcommand exits `2` without echoing arbitrary tokens) with `install`, `status` and `uninstall` ([Section 3](#3-what-is-installed-and-removing-it)). `<cli> skill install` takes:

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

## 3. What Is Installed, and Removing It

Skills managers such as [Aluco](https://github.com/stridelabs-ai/aluco) read this. It adds to the contract above and changes nothing in it: an older CLI still accepts the new marker, and a newer one still accepts a marker without the second line.

### The fingerprint

Take every regular file under the skill directory except this CLI's own marker at the top and any `.DS_Store`. Write one line for each, `<sha256 of its bytes, lowercase hex>` + two spaces + `<path relative to the directory, with />` + newline, ordered by the bytes of the path. The fingerprint is the SHA-256 of those lines together. A symlink or special file inside the directory never matches.

```bash
cd ~/.agents/skills/<name> && find . ! -type f ! -type d   # must print nothing
find . -type f ! -path './.<cli>-managed' ! -name .DS_Store -printf '%P\n' \
  | LC_ALL=C sort | xargs -d '\n' sha256sum -- | sha256sum
```

Test vector: `SKILL.md` holding `hello\n` and `references/a.md` holding `world\n` give `fbd45a481ea0fd73ae4a10f6ad7ecec299c21f96c1cd2a0f27bdb5cf9bfaa297`.

Readers take the CLI and version from the first line and the fingerprint from the line that matches `files sha256 (...)`, and skip any other line. The marker must end in `)` and one newline, because installers from before the fingerprint check for that.

### `<cli> skill status [--project] [--json]`

Reads only. Exits `0` whatever it finds, and `1` only when it can't look.

```json
{
  "cli": "<cli>",
  "version": "<version of this binary>",
  "scope": "user",
  "skills": [
    {
      "skill": "<name>",
      "state": "managed",
      "dir": "/abs/path/to/.agents/skills/<name>",
      "link": "/abs/path/to/.claude/skills/<name>",
      "installed_version": "<version in the marker>",
      "edited": false,
      "outdated": true
    }
  ],
  "update": ["<cli>", "skill", "install"],
  "remove": ["<cli>", "skill", "uninstall"]
}
```

- `skills` is always a list, with one entry for every skill the binary ships.
- `state`: `"managed"` (a real directory with this CLI's marker), `"missing"` (nothing there), or `"unmanaged"` (something else is there). The last three fields are present only when it is `"managed"`.
- `link`: present when the Claude Code link exists and leads to `dir`. A Claude Code directory that the CLI can't use (a symlinked `.claude` under `--project`, say) means no link. It doesn't stop `status` or `uninstall` from handling the copy.
- `edited`: whether the files still match the marker's fingerprint. With no fingerprint in the marker it is `false` when the files are the ones this binary ships, and otherwise `null`, for unknown.
- `outdated`: whether this binary ships other files than the ones it last wrote, going by the marker's fingerprint, or by the files themselves when there is none. A new version with the same files is not outdated. Whether a newer CLI is out is a separate question.
- `update` and `remove` are argument lists to run as they are. They carry `--project` in project scope, and `update` keeps the link as it is: `--no-claude` when a user-scope copy has no link, and `--claude` when a project copy has one.

### `<cli> skill uninstall [--project] [--force] [--json]`

- Removes the canonical directory, and the Claude Code link when it leads there (a dangling link to that slot included). A link that leads elsewhere stays.
- Refuses a copy whose `edited` is `true` or `null` without `--force`. Refuses an `unmanaged` one **even with** `--force`: it isn't the CLI's to delete.
- With `--force` the marker alone decides. Don't compute the fingerprint then: a file that can't be read must not stop the removal that `--force` allows.
- Checks every skill before it touches any, moves them out of `skills/` before deleting, checks them again there, and puts everything back if a step fails.
- Without `--force`, deletes only the paths that this last check listed: files first, then directories while they are empty, and never the tree as a whole. A program that still has the folder open can add a file after the check. That file stays, with the directory that holds it, and the result says where it is.
- Holds to the install rules in [Section 5](#5-safety-atomicity--rollback-invariants): with `--project` it refuses symlinked parents and confines every move and delete to the checkout.
- Nothing to remove is a success. JSON: `{"cli", "version", "scope", "skills": [{"skill", "status", "dir", "link"}]}`, where `status` is `"removed"` or `"absent"` and `link` is present when a link was removed. An optional `note` says what couldn't be cleaned up.

`install` is unchanged: it replaces a managed copy, hand edits included. A manager that wants to keep edits reads `edited` first and saves a copy.

## 4. Embedding the Skill in the Binary

- Embed the skill directory directly from the repository root (`skills/<name>/`) into the binary at build time (e.g., Go `//go:embed skills/<name>`, Rust `include_dir!`, etc.) so there is **one source of truth** shared by the CLI installer, `npx skills`, and any Claude Code plugin manifest.
- Add a unit test asserting `SKILL.md` is embedded, non-empty, and has valid frontmatter (`name` matches `<name>`, `description` <= 1024 chars).
- Keep the skill self-contained (all referenced files live inside `skills/<name>/`).

## 5. Safety, Atomicity & Rollback Invariants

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

## 6. Safe User-Scope Discovery Rules (for Agent Harnesses / CLIs)

When a tool discovers skills from disk:
- Scan user `~/.agents/skills/<name>/SKILL.md` (flat one-level layout) alongside `~/.claude/skills/` (with distinct-directory name collisions resolving in favor of `~/.claude/skills/`).
- Under **user** skill roots (including dotfiles-symlinked `~/.agents/skills` or `~/.claude/skills` roots), follow **top-level** symlinked skill directories (`depth == 0`) to read their direct regular `SKILL.md`:
  - Deduplicate by inode (`os.SameFile`) so `~/.claude/skills/<name>` -> `~/.agents/skills/<name>` appears **once** and spends one file-budget slot.
  - Reject dangling links, symlink loops, non-directory targets, nested symlinks (`depth > 0`), symlinked `SKILL.md` files, and project-level symlinks.
  - Pin directory opens with `Lstat` + `O_NOFOLLOW | O_NONBLOCK` + `os.SameFile` so FIFOs or intra-root symlink races cannot block or escape.
  - Preserve tool-specific cache exclusions by directory identity (`os.SameFile`), e.g., excluding `~/.claude/skills/synced` and `~/.cursor/plugins`.

## 7. Required Tests & Docs

Every CLI implementing this convention should ship:
1. Unit tests covering: fresh user install, idempotent `unchanged` re-run, content upgrade, `--no-claude`, `--project`, `--project --claude`, `--claude --no-claude` exit `2`, unmanaged dir/file/foreign-symlink refusal + `--force` replacement, dotfiles-symlinked `~/.claude`, aliased & nested destination overlap refusal even with `--force`, `--project` symlink-parent refusal, dangling managed link recovery, two-destination rollback, and zero temp leftovers. For Section 3: the fingerprint test vector, a fresh install reading as not edited and not outdated, an edited, added and missing file, a marker without a fingerprint, `update` with and without a link, uninstall of a clean, edited, unmanaged and absent skill, `--force` on a copy with a file that can't be read (run as an ordinary user), a file added after the last check surviving, and a foreign link left in place.
2. Process-level CLI tests verifying exit codes, JSON keys, and (for agent hosts) end-to-end discovery deduplication.
3. CLI reference documentation covering every flag, exit code, JSON field, and post-upgrade refresh workflow.
