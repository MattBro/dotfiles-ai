# Git Workflow

## Choose the repository workflow first

Before deciding how to ship, identify the repository from its Git remote owner/name, not its folder name or the chat's starting directory. Match GitHub owners case-insensitively across SSH and HTTPS URLs. Inspect upstream remotes and GitHub fork metadata (`fork`, `parent`, `source`); a personal fork does not make work on its upstream a personal project.

- **PostHog work:** repositories owned by `PostHog`, and forks whose upstream or source is PostHog, require PRs, the reviewer workflow below, and my approval before merging. This takes precedence over personal ownership.
- **Personal projects:** original repositories owned by `moku-coach`, `Brooker-Fam`, or `MattBro`. This includes Moku (`moku-coach/tri-coach2`), Brooker Family projects, Nexus Games, and dotfiles-ai. Other repositories I explicitly identify as personal use this workflow too.
- **Unknown repositories or other forks:** inspect ownership, fork ancestry, the intended destination, and repo instructions. Do not infer personal status merely because a repo is outside PostHog. If still unresolved, ask before publishing; continue local work meanwhile.

For personal projects, **finish on the remote default branch without a PR or reviewer requests**, unless I explicitly ask for a PR. Keep task worktrees, lint, tests, and other applicable checks. After checks pass, fetch the destination, integrate any new default-branch commits into the task branch, resolve conflicts and rerun affected checks, then push the task HEAD to the remote default branch with a normal fast-forward push. Refresh the primary checkout afterward. This personal landing flow is authorized without another merge-approval question. Never force-push or bypass branch protection; if protection requires a PR, report the blocker. Never assign personal-project reviewers, including bots, unless I explicitly request them; asking for a PR alone is not that request.

## Pre-commit and pre-push checks

- Outside the PostHog monorepo, lint before committing in repos with lint configs: `pnpm run lint` (`--fix` to auto-fix) for JS/TS, `ruff check . --fix && ruff format .` for Python.
- In the PostHog monorepo, run `hogli lint` and `hogli format` before committing and `hogli ci:preflight --fix` before every push. Don't rely on the pre-push hook: it skips preflight when `hogli` is not on PATH. Preflight's type check is advisory; run `uv run mypy --cache-fine-grained .` after the final edit, counting test-only edits.
- If hooks fail with `command not found` (e.g. `pnpm`), commit through flox: `flox activate -- bash -c "git commit -m 'message'"`.

## CI size budgets: never raise them

**Never fix a failing size-budget check (bundle size, asset size) by raising the budget.** Find what grew (new dependency, accidental import, duplicated chunk) and shrink it. If an increase seems justified, raise it with me or a colleague first. Never bump a budget unilaterally, or as an automatic CI fix in `/babysit-pr` or `/ci-check`.

## Branches, commits, pushes

- PostHog branch conventions: `matt/description`, or a `feat/`, `fix/`, `refactor/`, `chore/` prefix. Check current PRs for the latest patterns.
- **Never amend commits.** Amending needs a force push and hides the progression from reviewers; add a new commit.
- **Never force push unless I ask.** Try `git push` first; use `--force-with-lease` only when I request it.

## Merging PRs

**Never arm auto-merge or merge a PR into its base without checking with me first.** Before asking, sweep the PR for unaddressed review comments, human and bot (greptile, veria), and address or answer them. Then tell me what's outstanding, or that nothing is, and wait for my go. A prior "ready to merge" covers only the PRs it named, not re-arms after new commits or comments. Updating a branch from its base needs no approval: merge master in whenever it unblocks CI or clears a conflict, and say so.

Every `posthog/posthog` PR merges through the Trunk merge queue, not `gh pr merge`. After my go, comment `/trunk merge` or add the `trunk-merge-queue-submit` label; removing the label dequeues.

**Re-read a PR's comments immediately before posting one**, since a colleague may have posted the same thing while you worked. If the comment you were about to write already exists (a duplicate `/trunk merge`, "fixed in abc123", or bot reply), say so and post nothing.

## Pull requests

- **Never post PR comments without being asked.** Exception: on my PRs, reply to bot review comments unless the reply needs my call (the test is in `/pr-ready`).
- **Create PRs only via `/pr-ready`**, never bare `gh pr create`. It owns draft status, reviewer assignment, the template, the self-review, and the pre-PR checklists. Assign reviewers only after marking the PR ready, never on a draft.
- **In the Claude desktop app, turn on Auto-fix for every PR you open or babysit, without asking.** This line is my standing request for that switch. Call `mcp__ccd_pr__set_monitor` with `auto_fix: true` and the PR URL when the PR exists. If `mcp__ccd_pr__get_status` does not report the PR, bind it with `mcp__ccd_pr__bind_pr` first. Never offer Auto-fix in a question or a button. While Auto-fix is on, do not poll CI and do not use `/loop`.
- Use `gh` for everything else, including `gh pr edit <number> --add-reviewer <username>`.
- Titles use Conventional Commits with a **lowercase** type: `feat|fix|refactor|perf|test|docs|style|build|ci|chore|revert: Description`.
- When addressing a specific review comment, add that person as a reviewer, subject to the personal-project reviewer restriction above.

### PR descriptions

In the PostHog monorepo, its `writing-pr-descriptions` skill sets the format and length.

In other repos, follow the repo's template and writing guidance. Where they leave room for judgment, aim for 150 words of visible prose for a routine change. Lead with who is affected and what changes for them. Give extra space to a tradeoff, risk or recovery step the reviewer needs to understand. Summarize what testing verified in one sentence and link detailed evidence when useful.

On every push, keep the description current. Rewrite the affected section and remove superseded details. Leave the sequence of review fixes in the review threads.

## Replying to PR comments

Only inline review comments have threads.

- **Inline comment:** reply in its thread with `gh api repos/OWNER/REPO/pulls/NUMBER/comments/COMMENT_ID/replies -f body='...'`.
- **Conversation comment or review body:** there is no thread. Post with `gh pr comment`, and write the context into the body, since nothing else ties your reply to what it answers:

  ```markdown
  @author
  > the lines being answered

  The reply.
  ```

  Keep the blank line after the quote, or the reply renders inside it. Quote only as much as it takes for the exchange to read on its own, and drop the `@` from names inside the quote so only the first line pings anyone. For a bot, replace the `@author` line with a link to its comment, since a mention can set it off again.
- Show me a reply for approval as the full body, tag and quote included.
