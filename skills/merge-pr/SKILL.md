---
name: merge-pr
description: Verify CI checks are green, automatically choose merge commit vs squash from commit history without prompting, merge the pull request, delete the branch, and sync the local base branch.
argument-hint: "[pr-number]"
disable-model-invocation: true
---

# Merge PR

Merge a pull request after verifying CI checks have passed, deciding automatically between merge commit and squash based on commit history.

Use `$ARGUMENTS` as an optional PR number. If omitted, use the PR associated with the current branch.

## Steps

### 1. Identify and validate the PR
- With `$ARGUMENTS`:
  ```bash
  gh pr view $ARGUMENTS --json number,state,title,isDraft,headRefName,baseRefName,commits,url
  ```
- Otherwise:
  ```bash
  gh pr view --json number,state,title,isDraft,headRefName,baseRefName,commits,url
  ```
- Stop and inform the user if:
  - No PR is found.
  - `isDraft` is `true` (must be marked ready first).
  - `state` is already `MERGED` or `CLOSED`.

### 2. Verify CI checks are green
- Run `gh pr checks <number>`.
- Ignore informational bot review checks (e.g., CodeRabbit) when evaluating CI pass/fail.
- If any required check failed, stop and show which checks failed.
- If checks are still running, stop and suggest running `/watch-pr` first.

### 3. Choose merge strategy automatically (do not ask the user)
Inspect the PR's commits (`gh pr view <number> --json commits --jq '.commits[] | .messageHeadline'`) and decide directly:

- **Single commit:** Use `--merge` (squash is equivalent and `--merge` preserves commit identity).
- **Multiple commits — choose `--squash` when:**
  - Most commits are fix-ups, WIP checkpoints, review-addressing tweaks, lint/CI retries, or generic messages (e.g., `fix lint`, `fix tests`, `fix CI`, `address review`, `WIP`, `cleanup`, `nit`, or commits iterating on an earlier commit in the same PR).
- **Multiple commits — choose `--merge` when:**
  - Commits are clean, atomic milestones with distinct purposes worth keeping visible in history (e.g., gated plan milestones `M1`, `M2`, `M3` with descriptive commit messages).
- If the repository enforces only one merge method on GitHub (e.g., squash-only or merge-only), honor the repository's allowed method.

Never pause to ask the user which merge strategy to pick — make the call from the commit history and report your choice and brief rationale in Step 6.

### 4. Merge the PR
```bash
gh pr merge <number> --merge --delete-branch
# or
gh pr merge <number> --squash --delete-branch
```

### 5. Clean up local branch
```bash
git checkout <baseRefName>
git pull
git branch -d <headRefName>
```
If the local branch was already deleted or the working tree is in another branch/worktree, report any cleanup step skipped rather than force-deleting unmerged work.

### 6. Confirm success
Report:
- PR URL and title
- Merge strategy used (`merge commit` or `squash`) and one-line reason
- Confirmation that the local base branch is synced

## Error Handling
- **No PR found:** Inform the user and suggest passing a PR number.
- **Merge conflicts:** Inform the user that conflicts must be resolved before merging.
- **Permission or branch-protection errors:** Surface the exact GitHub message so the user knows what approval or bypass is required.
