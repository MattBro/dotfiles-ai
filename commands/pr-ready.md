---
description: Prepare a draft PR, review the diff, and verify the final commit before requesting review
allowed-tools: Bash, Read, Grep, Glob, Agent, WebSearch, WebFetch
---

# Pre-PR Readiness Check

Prepare a draft PR for Matt’s decision on when to request review.

## Repository policy guard

Before any PR action, classify the repository using the policy in
`claude/git-workflow.md`. For a confirmed personal repository, stop this PR
flow and follow that policy's personal landing flow unless Matt explicitly
requests a PR (including directly invoking this command). An agent choosing
this command on its own is not an explicit PR request.

For an explicitly requested personal PR, creating or marking it ready does
not authorize requesting reviewers. Skip reviewer selection, assignment, and
review-request checklist items unless Matt explicitly asks for reviewers.
This guard applies to every step below and any workflow it invokes.

> **In the PostHog monorepo, the repo's own skills supersede parts of this
> command.** Use `writing-pr-descriptions` for the PR body and
> `running-ci-preflight` for final checks. They only load when the session started
> inside the checkout; otherwise read them from
> `~/dev/posthog/.agents/skills/<name>/SKILL.md`.

## 1. Get context

Work in the feature-branch worktree. Resolve the destination repository and base branch once. For an existing PR, use its declared base. For a new PR, use the intended target (the parent branch for a stack), falling back to the destination's default branch.

Set `base_remote` to the remote for the destination and `base_branch` to the resolved branch. Fetch it and record the merge base for the review:

```bash
git fetch "$base_remote" "refs/heads/$base_branch" &&
    review_base=$(git merge-base FETCH_HEAD HEAD) &&
    git diff --name-only "$review_base" HEAD
```

Use this same diff for the PR description, review, and changed paths. In the PostHog monorepo, pass the paths to the ownership resolver:

```bash
git diff --name-only "$review_base" HEAD | hogli owners:resolve --json
```

Record the resolved team for later reviewer assignment. Fall back to
`PostHog/team-growth` only when the paths come back unowned. Do not assign the
reviewer while the PR is a draft.

## 2. Create draft PR

Create the draft in the resolved destination with `--base "$base_branch"`, or update the existing draft. Use the repo's PR template and the [PR description guidance](../claude/git-workflow.md#pr-descriptions).

Do not pass `--reviewer` or otherwise request a review when creating or updating
the draft. Reviewer assignment happens only after Matt asks to mark the PR ready
for review, and personal PRs also require an explicit request for reviewers.

Get the PR number for the review.

In the Claude desktop app, turn on Auto-fix for the draft now, without asking (`claude/git-workflow.md` → Pull requests).

## 3. Review the diff

Start one independent, read-only review subagent. Give it the merge-base SHA, head SHA, applicable repo rules, and available test evidence. Ask it to trace changed behavior through callers and tests. For each actionable defect introduced by the diff, report the file and line, triggering scenario, impact, and supporting evidence. A clean diff can have zero findings.

Add a read-only specialist when the diff raises a distinct question, such as whether a migration is safe during a rolling deploy or a billing retry can charge twice. Give each specialist that question. Consult past reviews or official docs when they can settle a specific point.

For auth changes, check exception details exposed to clients, redirect validation, rate limits, and secret logging where applicable. For billing changes, check monetary types, pricing or limits, and exception reporting.

Verify findings against the diff, prioritize by impact, and fix in-scope defects. The implementing agent owns fail-before-fix evidence for every new test, including tests added for bot feedback. Where evidence is missing, keep the test in place, temporarily remove its fix in the task worktree, run the test, and restore the fix. Confirm the test failed for the expected reason and passes with the fix. Strengthen the test and repeat if it passed both ways. The reviewers inspect the evidence and flag gaps.

## 4. Answer bot review comments

Read what the bot reviewers (greptile-apps, coderabbitai, veria, graphite-app, copilot) posted on the draft. Findings with no thread, such as ones outside the diff, land in review bodies and conversation comments, so read all three:

```bash
gh api --paginate repos/ORG/REPO/pulls/NUMBER/comments
gh api --paginate repos/ORG/REPO/pulls/NUMBER/reviews
gh api --paginate repos/ORG/REPO/issues/NUMBER/comments
```

Fix each finding that holds up, then reply without asking: what was fixed, linking the commit once it is on the remote, or why the suggestion was declined, with the evidence. Reply to an inline comment in its thread with `gh api repos/ORG/REPO/pulls/NUMBER/comments/COMMENT_ID/replies -f body='...'`. Answer the findings with no thread in one PR conversation comment (`gh pr comment NUMBER`), quoting and linking each one above its answer (see `claude/git-workflow.md` → Replying to PR comments). Skip summaries and status notes that add no finding of their own.

Hold a reply when it needs Matt's call: it makes a product or policy decision, changes the PR's scope, commits Matt to future work, disagrees with a position a human reviewer took, or answers a security-sensitive finding. Draft those and list them in the report.

Re-read the PR's comments right before posting (see `claude/git-workflow.md` → Merging PRs), and follow the reply rules in `/babysit-pr` for tone and commit links. If no bot has reviewed yet, say so in the report.

## 5. Verify the final commit

Follow the repo's required checks and the [pre-commit and pre-push rules](../claude/git-workflow.md#pre-commit-and-pre-push-checks) on every fix. In the PostHog monorepo, use `running-ci-preflight` and the [hogli rules](../claude/posthog/hogli.md) for preflight, run `hogli test --changed`, and run `pnpm --filter=@posthog/frontend typescript:check` for affected frontend code. Run the full mypy command in the pre-push rules after the last edit, including test-only edits. In other repos, use the project's lint, type checks, and affected tests.

After review fixes, bot fixes, and any formatter edits, confirm the required checks cover the final tree. Push the verified changes and confirm the PR head matches the verified commit. If the head or target changes, fetch the declared base again, recompute the merge base, inspect the new diff, refresh ownership if paths changed, and rerun affected checks. Report any failed or missing checks and unresolved findings.

Check the lowercase Conventional Commit title. Update the PR description against the final diff using the guidance in step 2. For repos using the default guidance, include screenshots for frontend changes and describe any manual check in enough detail to reproduce it.

## 6. Report and stop: never mark ready without an explicit go

**The PR stays a draft until Matt explicitly says to mark it ready.** Never run `gh pr ready` as part of this command, even if every checklist item passes. A green checklist means "ready for Matt's go", not "ready for review".

When the flow completes, notify Matt that it's done:

1. Send a push notification (PushNotification tool) if available — short: repo, PR title, and whether the checklist is green or has open findings.
2. In the session, report: the PR link (title + URL, never a bare number), the compiled findings and what was fixed vs noted, the checklist state, and the explicit line "Draft — say the word to mark it ready."

Only after Matt gives the go:

1. Run `gh pr ready NUMBER`.
2. Assign the reviewer resolved in step 1 with `gh pr edit NUMBER --add-reviewer REVIEWER`. For personal PRs, do this only if Matt explicitly requested reviewers.
3. In `PostHog/posthog` only, request a stamphog review when its gates pass. Run the gates-only dry run from the refreshed primary checkout, because stamphog reads its policy from the default branch:

   ```bash
   cd ~/dev/posthog
   uv run products/stamphog/packages/pr-approval-agent/review_pr.py NUMBER --dry-run --output-json "$TMPDIR/stamphog-NUMBER.json" >/dev/null
   jq -e 'all(.gates[]; .passed)' "$TMPDIR/stamphog-NUMBER.json" && gh pr edit NUMBER --add-label stamphog
   ```

   Decide from the JSON. The printed "would proceed to LLM review" line appears even when a gate fails. When a gate fails (auth, billing, migrations, CI, size), skip stamphog and leave the PR to the human reviewer. Use the label, not the `stamphog-review-runs-create` MCP tool: the label re-reviews after every push `/babysit-pr` makes, and an MCP request covers one head only.
4. In the Claude desktop app, do not run `/babysit-pr`. Auto-fix already watches the PR (`claude/git-workflow.md` → Pull requests). Elsewhere, run `/babysit-pr` on it to monitor CI, address review comments, and fix any issues that come up.
