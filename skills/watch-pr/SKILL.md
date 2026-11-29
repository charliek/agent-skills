---
name: watch-pr
description: Watch a pull request's CI checks and bot reviews to green, diagnosing failures, handling infra flakes with a circuit breaker, and addressing inline review comments. Use when monitoring an open PR after pushing changes.
argument-hint: "[pr-number]"
disable-model-invocation: true
---

# Watch PR

Watch a pull request's CI checks and bot reviews until everything is green, fixing real issues along the way.

Use `$ARGUMENTS` as an optional PR number. If omitted, use the PR associated with the current branch.

## Steps

### 1. Identify the PR
- With `$ARGUMENTS`: `gh pr view $ARGUMENTS --json number,headRefName,baseRefName,url`
- Otherwise: `gh pr view --json number,headRefName,baseRefName,url`
- If no PR is found, stop and inform the user.

### 2. Wait for CI checks
- Run `gh pr checks <number> --watch --fail-fast`.
- If `--watch` is unavailable, poll `gh pr checks <number>` every 30 seconds.
- Ignore informational bot review checks (for example, CodeRabbit or Greptile) when determining CI pass/fail.
- `--fail-fast` exits on the *first* failing check — including informational bot checks — while required CI may still be running. When it returns, inspect what actually failed: if only a bot review check tripped, resume with `gh pr checks <number> --watch` (without `--fail-fast`).
- Do not pass `--required` blindly; repos without branch protection return an empty check list with `--required`.

### 3. Evaluate CI results
- If all required checks passed, move to Step 5.
- If any required check failed, proceed to Step 4.

### 4. Handle CI failures
- Identify the failed check from `gh pr checks <number>` and extract the run ID from its URL.
- Fetch failure logs: `gh run view <run-id> --log-failed`.
- Read the repository's CI workflow configuration to understand what the job actually runs. Never hardcode job names or language assumptions.
- Run equivalent checks locally (synchronously, unpiped) to verify the fix before pushing.
- Commit the fix, push, and return to Step 2.
- **Infra flakes:** `gh run rerun <run-id> --failed` is refused while a workflow run is still in progress — wait for the run to settle first.
- **Circuit breaker:** Count infrastructure reruns as well as code fixes. After one rerun of the same job, a second failure stops the loop and asks the user for guidance. If the same check fails on a *different* test each run, note that it looks like runner load rather than a branch regression, and still stop after two reruns.

### 5. Check bot reviews
- Inspect PR checks for automated review bots (e.g., CodeRabbit, Greptile). More than one may review.
- Verify an actual review body was posted — a rate-limited bot can show a passing check with an empty review.
- Poll `gh pr view <number> --json reviews,comments`. If a bot has not produced a review after ~10 minutes (or reports rate limiting), do not block indefinitely — note it and move to Step 7.

### 6. Handle inline review comments
- Always list inline comments via:
  ```bash
  gh api --paginate "repos/{owner}/{repo}/pulls/<pr>/comments"
  ```
  `gh pr view --json reviews,comments` omits inline comment bodies and IDs. Read any single comment in full with `gh api "repos/{owner}/{repo}/pulls/comments/<id>"`.
- Evaluate every finding on its merits: fix real bugs, correctness issues, and meaningful quality improvements; skip genuine nitpicks and style-only noise.
- Check proposed fixes against the PR's pinned design decisions before applying them — automated reviewers frequently push deliberate choices back toward defaults.
- Reply on the thread so every disposition lives next to the finding:
  ```bash
  gh api --method POST "repos/{owner}/{repo}/pulls/<pr>/comments/<root-id>/replies" -f body="..."
  ```
  `<root-id>` must be the thread's root comment (`in_reply_to_id` if present; GitHub rejects replies to replies).
- If updating the PR description, use:
  ```bash
  gh api -X PATCH "repos/{owner}/{repo}/pulls/<pr>" -F body=@<file>
  ```
  and verify the update took effect (`gh pr edit --body-file` can fail on repos with legacy Projects metadata).
- If you made code changes, commit, push, and return to Step 2.

### 7. Report results
- State whether all required CI checks passed.
- Summarize CI fixes, flake reruns, and review findings addressed or skipped.
- When everything is green, note that the PR is ready for `/merge-pr` (or owner merge).
