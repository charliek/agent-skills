---
name: deploy-build
description: Create a date-based release tag (vYYYY.MM.DD[.N]) with a CHANGELOG.md entry on main to trigger tag-based Docker image builds and site deployment workflows.
disable-model-invocation: true
---

# Deploy Build

Create a new deployment release by generating a `CHANGELOG.md` entry, committing it on `main`, and pushing an annotated date-based version tag (`vYYYY.MM.DD` or `vYYYY.MM.DD.2`, etc.).

**Execution discipline.** Release operations move refs and create tags — never chain destructive steps through `&&` with piped output (e.g., `git commit -m ... | tail -3 && git tag ...`). Piping masks the exit status of the left side, so a failed commit can advance to tagging the wrong SHA. Run each destructive step individually, verify the post-step check, then proceed.

## Steps

### 1. Check branch
```bash
git branch --show-current
```
Must print `main` (or the repository's default deploy branch). If not, stop and inform the user.

### 2. Check working tree
```bash
git status --porcelain
```
Must be empty. If there are uncommitted changes, stop and ask the user how to proceed.

### 3. Verify CI status on HEAD
```bash
gh run list --commit "$(git rev-parse HEAD)" --status completed --json conclusion,name
```
All workflows on `HEAD` must have conclusion `success`. If CI is still running or failed, stop and inform the user.

### 4. Determine date-based tag
- Format: `vYYYY.MM.DD` (e.g., `v2026.04.12`).
- Check existing tags for today:
  ```bash
  git tag -l "v$(date +%Y.%m.%d)*"
  ```
- If none exist for today, use `vYYYY.MM.DD`.
- If tags already exist for today, increment the suffix: `v2026.04.12` -> `v2026.04.12.2` -> `v2026.04.12.3`.
- Confirm the proposed tag with the user before mutating git history.

### 5. Generate changelog entry
Find the previous date-based deploy tag (ignoring any semver `vX.Y.Z` tags):
```bash
git describe --tags --abbrev=0 --match "v2[0-9][0-9][0-9].*" 2>/dev/null
```
Collect commits since that tag (`git log <previous-tag>..HEAD --oneline`, or `git log --oneline` if this is the first deploy tag) and summarize changes concisely grouped by features, fixes, and updates.

### 6. Update `CHANGELOG.md`
Read `CHANGELOG.md` (create it if missing) and prepend the new section after the top-level header:

```markdown
## vYYYY.MM.DD

- Change 1
- Change 2
```

### 7. Commit the changelog
Stage `CHANGELOG.md` and commit using inline `-m` flags (never `git commit -F <file>`):

```bash
git add CHANGELOG.md
git commit -m "Release vYYYY.MM.DD"
```

Verify the commit landed before tagging:
```bash
if [ "$(git log -1 --pretty=%s)" = "Release vYYYY.MM.DD" ]; then
  echo "OK"
else
  echo "STOP: last commit subject is not Release vYYYY.MM.DD" >&2
  exit 1
fi
```

### 8. Create annotated tag and push
Create an **annotated** tag so `git push --follow-tags` pushes it (lightweight tags are ignored by `--follow-tags`):

```bash
git tag -a vYYYY.MM.DD -m "vYYYY.MM.DD"
```

Verify the tag points at `HEAD`:
```bash
if [ "$(git rev-list -n1 vYYYY.MM.DD)" = "$(git rev-parse HEAD)" ]; then
  echo "tag SHA OK"
else
  echo "STOP: tag does not point at HEAD" >&2
  exit 1
fi
```

Push commit and tag together:
```bash
git push --follow-tags
```

### 9. Confirm success
Fetch the repository URL (`gh repo view --json url --jq '.url'`) and print:
- `<repo-url>/releases/tag/vYYYY.MM.DD`
- `<repo-url>/actions`

## Prerequisites

See [references/setup.md](references/setup.md) for the tag-triggered GitHub Actions Docker build/push workflow.
