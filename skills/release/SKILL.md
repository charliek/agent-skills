---
name: release
description: Cut a two-commit + annotated-tag semver release using scripts/release/update-version.sh, or bootstrap a repository onto the release convention when asked to set up releases.
argument-hint: "[vX.Y.Z | setup]"
disable-model-invocation: true
---

# Release

Cut a semver release (`vX.Y.Z`) using a two-commit + annotated-tag workflow where:
- **You (the agent)** own judgment (verifying CI, drafting `CHANGELOG.md`, checking overrides, enforcing release gates).
- **`scripts/release/update-version.sh`** owns mechanical manifest and lockfile version bumps.
- **CI (`.github/workflows/release.yml`)** owns building, signing, and publishing release artifacts.

**Setup mode:** If `$ARGUMENTS` is `setup` or the user asks to bootstrap/configure releases on a repository (or `scripts/release/update-version.sh` is missing and they want to set it up), read [references/setup.md](references/setup.md) and walk through the conversational bootstrap instead of cutting a release.

## Execution Discipline

Release commands move refs and create tags — **never** chain destructive steps with `&&` through pipes (`git commit ... | tail -3 && git tag ...` masks the commit's exit status and can tag the wrong SHA). Run each destructive step individually, run its post-step verification check, and stop immediately if any check fails.

## Steps

### 0. Check `RELEASING.md` for repo overrides
```bash
if [ -e RELEASING.md ]; then cat RELEASING.md; else echo "no RELEASING.md"; fi
```
If `RELEASING.md` exists, note any repo-specific overrides (previous-tag command, changelog scope/heading style, CI check name, commit shape, push rules). Where `RELEASING.md` and this skill disagree, `RELEASING.md` wins — state which override you are following.

### 1. Verify branch is `main`
```bash
git branch --show-current
```
Must print `main` (unless overridden in `RELEASING.md`). Stop if not.

### 2. Verify working tree is clean
```bash
git status --porcelain
```
Must be empty. If dirty, ask the user before proceeding.

### 3. Verify CI is green on `HEAD`
Check the repo's required CI check (default `ci-success`, or the check named in `RELEASING.md`):
```bash
gh api "repos/$(gh repo view --json nameWithOwner -q .nameWithOwner)/commits/$(git rev-parse HEAD)/check-runs?check_name=ci-success" \
  --jq '.check_runs | sort_by(.started_at) | last | {status, conclusion}'
```
Expected: `{"status": "completed", "conclusion": "success"}`. If the repo does not define `ci-success`, inspect all check runs on `HEAD` (`gh run list --commit "$(git rev-parse HEAD)" --json name,status,conclusion`) and confirm every CI workflow succeeded. Stop if CI is red or still running.

### 4. Resolve and validate version
- If `$ARGUMENTS` matches `^v[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9.-]+)?$`, use it; otherwise ask the user for the version (e.g., `v0.2.0`, `v1.0.0-rc1`).
- Confirm the tag does not already exist:
  ```bash
  git tag -l "vX.Y.Z"
  ```
  Must be empty.

### 5. Confirm `scripts/release/update-version.sh` is executable
```bash
test -x scripts/release/update-version.sh
```
If missing or non-executable, **stop** — do not manually hand-edit manifests and lockfiles. Offer to run `/release setup` (following [references/setup.md](references/setup.md)).

### 6. Draft the `CHANGELOG.md` entry
Find the previous semver tag (excluding date-based deploy tags `vYYYY.MM.DD*`):
```bash
git describe --tags --abbrev=0 --match "v[0-9]*.[0-9]*.[0-9]*" --exclude "v2[0-9][0-9][0-9].*" 2>/dev/null
```
Inspect commits since that tag (`git log <prev>..HEAD --oneline`, and `gh pr view <num>` when helpful). Match the existing `CHANGELOG.md` style and prepend the new `vX.Y.Z` section beneath the top header, grouped concisely by features, fixes, docs, and maintenance.

### 7. Commit the changelog
Stage `CHANGELOG.md` and commit with inline `-m` flags (never `git commit -F <file>`):
```bash
git add CHANGELOG.md
git commit -m "docs(changelog): vX.Y.Z entry"
```
Verify:
```bash
if [ "$(git log -1 --pretty=%s)" = "docs(changelog): vX.Y.Z entry" ]; then
  echo "OK"
else
  echo "STOP: last commit subject is not the changelog commit" >&2
  exit 1
fi
```

### 8. Run `scripts/release/update-version.sh`
Pass the version **without** the leading `v`:
```bash
./scripts/release/update-version.sh X.Y.Z
```
If the script fails, stop and diagnose the real issue (e.g., manifest format change or lockfile drift).

### 9. Commit the version bump (when files changed)
Check `git status --porcelain`. If the script updated manifests/lockfiles (for pure Go tag-driven repos, the script may be an intentional no-op):
```bash
git add -u
git commit -m "chore(version): bump to X.Y.Z"
```
Verify:
```bash
if [ "$(git log -1 --pretty=%s)" = "chore(version): bump to X.Y.Z" ]; then
  echo "OK"
else
  echo "STOP: last commit subject is not the version-bump commit" >&2
  exit 1
fi
```

### 10. Create annotated tag on `HEAD`
```bash
git tag -a vX.Y.Z -m "vX.Y.Z"
```
Verify tag SHA matches `HEAD`:
```bash
if [ "$(git rev-list -n1 vX.Y.Z)" = "$(git rev-parse HEAD)" ]; then
  echo "tag SHA OK"
else
  echo "STOP: tag does not point at HEAD" >&2
  exit 1
fi
```

### 11. Push commits and tag together
```bash
git push --follow-tags
```
Never push the tag separately from the commits.

### 12. Confirm
Print `<repo-url>/releases/tag/vX.Y.Z` and `<repo-url>/actions` so the user can watch the release workflow.

## What This Skill Does Not Do
- Never manually bumps version manifests/lockfiles when `update-version.sh` is missing.
- Never force-updates an existing published tag.
- Never auto-merges open PRs before cutting a release.
