# Release Convention Setup

Conversational bootstrap for adopting the two-commit + annotated-tag release convention on a repository. Survey what already exists, ask what the repo ships, show diffs before writing any file, and **never auto-commit** or silently mutate GitHub secrets or branch-protection rulesets.

## Phase 1 — Survey

Inspect the current working directory (never copy blindly from sibling repos):

```bash
ls Cargo.toml pyproject.toml package.json .claude-plugin/plugin.json \
   build.gradle build.gradle.kts go.mod 2>/dev/null
ls .github/workflows/release.yml scripts/release/update-version.sh \
   RELEASING.md CHANGELOG.md 2>/dev/null
```

Report a compact status table marking each phase `DONE`, `PARTIAL`, or `NEEDS DOING`:
- Artifact pipelines chosen
- Release bot / secrets / ruleset bypass configured
- `scripts/release/update-version.sh` executable
- `.github/workflows/release.yml`
- `RELEASING.md`

Skip `DONE` phases unless the user asks to refresh them.

## Phase 2 — Choose Artifact Pipelines

Ask which distribution channels the repo needs:
- GitHub Release with binary/archive assets
- Homebrew tap formula update
- Package registry publish (PyPI, crates.io, npm)
- Container image push (GHCR, Artifact Registry, ECR, Docker Hub)
- Signed/notarized desktop bundles (e.g., macOS Developer ID + Sparkle appcast)
- Linux apt/deb dispatch
- Claude Code plugin manifest version sync

## Phase 3 — Credentials & Branch Protection

If `main` requires status checks or PRs, pushing release commits directly requires either:
- Admin role in a GitHub repository **ruleset** `bypass_actors` (for local `git push --follow-tags`), and/or
- A scoped GitHub App (`RELEASE_BOT_CLIENT_ID` + `RELEASE_BOT_APP_KEY`) installed on the repo (and any cross-repo tap/apt target repos) so CI post-release jobs mint short-lived tokens via `actions/create-github-app-token` instead of long-lived PATs.

Always show proposed `gh api` / `gh secret set` commands to the user so they execute credential and branch-protection mutations explicitly.

## Phase 4 — Draft `scripts/release/update-version.sh`

Follow the strict script contract:
1. Accepts exactly one argument: the semver string **without** a leading `v` (e.g., `1.2.3` or `1.2.3-rc1`), and validates its format.
2. Idempotent: running twice with the same version produces zero diff on the second run.
3. Offline-safe: regenerates lockfiles without network access (e.g., `cargo update --workspace --offline`).
4. Self-verifying: asserts every expected manifest was updated and exits non-zero if a pattern fails to match.
5. Leaves `git add` and `git commit` to `/release` (never stages or commits).
6. For pure Go modules whose version is injected via `-ldflags` from the git tag at build time, ship a minimal documented no-op script that validates the semver arg and exits `0`.

Mark `chmod +x scripts/release/update-version.sh` and test locally with a throwaway dry-run version (`./scripts/release/update-version.sh 0.0.0-test && git diff && git checkout -- .`).

## Phase 5 — Draft `.github/workflows/release.yml`

Compose jobs cleanly for the chosen pipelines:
1. **`version-check`** — confirms the pushed tag `vX.Y.Z` matches the repo's manifest version (when manifests carry a version).
2. **`ci-gate`** — confirms CI passed on the tagged commit (or runs tests/lint before publishing).
3. **`build`** — builds platform artifacts and attaches them to a draft GitHub Release.
4. **`finalize-release`** — publishes the GitHub Release once all builds succeed.
5. **Post-release jobs** (Homebrew tap, apt dispatch, container push, etc.) — depend on `finalize-release`.

Always show the full proposed file (or unified diff against an existing `release.yml`) before writing.

## Phase 6 — Draft `RELEASING.md`

Document for future maintainers and agents:
- Exact release command (`/release vX.Y.Z`)
- Which manifests `scripts/release/update-version.sh` updates
- Any overrides to the default `/release` steps (branch name, check name, changelog style)
- Required GitHub secrets, ruleset bypasses, and common failure recovery steps

## Phase 7 — Handoff

Never auto-commit. Summarize the drafted files (`scripts/release/update-version.sh`, `.github/workflows/release.yml`, `RELEASING.md`) so the user can review, commit, and run `/release vX.Y.Z` when ready.
