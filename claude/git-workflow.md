# Git Workflow

## Choose the repository workflow first

Before deciding how to ship, identify the repository from its Git remote owner/name, not its folder name or the chat's starting directory. Match GitHub owners case-insensitively across SSH and HTTPS URLs. Inspect upstream remotes and GitHub fork metadata (`fork`, `parent`, `source`); a personal fork does not make work on its upstream a personal project.

- **PostHog work:** repositories owned by `PostHog`, and forks whose upstream or source is PostHog, require PRs, the reviewer workflow below, and my approval before merging. This takes precedence over personal ownership.
- **Personal projects:** original repositories owned by `moku-coach`, `Brooker-Fam`, or `MattBro`. This includes Moku (`moku-coach/tri-coach2`), Brooker Family projects, Nexus Games, and dotfiles-ai. Other repositories I explicitly identify as personal use this workflow too.
- **Unknown repositories or other forks:** inspect ownership, fork ancestry, the intended destination, and repo instructions. Do not infer personal status merely because a repo is outside PostHog. If still unresolved, ask before publishing; continue local work meanwhile.

For personal projects, **finish on the remote default branch without a PR or reviewer requests**, unless I explicitly ask for a PR. Keep task worktrees, lint, tests, and other applicable checks. After checks pass, fetch the destination, integrate any new default-branch commits into the task branch, resolve conflicts and rerun affected checks, then push the task HEAD to the remote default branch with a normal fast-forward push. Refresh the primary checkout afterward. This personal landing flow is authorized without another merge-approval question. Never force-push or bypass branch protection; if protection requires a PR, report the blocker. Never assign personal-project reviewers, including bots, unless I explicitly request them; asking for a PR alone is not that request.

## Before committing

- Outside the PostHog monorepo, lint before committing in repos with lint configs: `pnpm run lint` (`--fix` to auto-fix) for JS/TS, `ruff check . --fix && ruff format .` for Python.
- If hooks fail with `command not found` (e.g. `pnpm`), commit through flox: `flox activate -- bash -c "git commit -m 'message'"`.

## CI size budgets: never raise them

**Never fix a failing size-budget check (bundle size, asset size) by raising the budget.** Find what grew (new dependency, accidental import, duplicated chunk) and shrink it. If an increase seems justified, raise it with me or a colleague first. Never bump a budget unilaterally, or as an automatic CI fix in `/babysit-pr` or `/ci-check`.

## Branches, commits, pushes

- PostHog branch conventions: `matt/description`, or a `feat/`, `fix/`, `refactor/`, `chore/` prefix. Check current PRs for the latest patterns.
- **Never amend commits.** Amending needs a force push and hides the progression from reviewers; add a new commit.
- **Never force push unless I ask.** Try `git push` first; use `--force-with-lease` only when I request it.

## Merging PRs

**Never arm auto-merge or merge a PR into its base without checking with me first.** Before asking, sweep the PR for unaddressed review comments, human and bot (greptile, veria), and address or answer them under the reply rules below. Then tell me what's outstanding, or that nothing is, and wait for my go. A prior "ready to merge" covers only the PRs it named, not re-arms after new commits or comments. Updating a branch from its base needs no approval: merge master in whenever it unblocks CI or clears a conflict, and say so.

For the PostHog monorepo, follow the repo's `merging-prs` skill after my approval.

## Pull requests

- **On PRs I author, replying to reviewers is part of the fix.** Follow "Replying to PR comments" below. Other PR comments, including reviews of someone else's PR, need my explicit request.
- **Create PRs only via `/pr-ready`**, never bare `gh pr create`. It owns draft status, reviewer assignment, the template, the self-review, and the pre-PR checklists. Assign reviewers only after marking the PR ready, never on a draft.
- **In the Claude desktop app, turn on Auto-fix for every PR you open or babysit, without asking.** This line is my standing request for that switch. Call `mcp__ccd_pr__set_monitor` with `auto_fix: true` and the PR URL when the PR exists. If `mcp__ccd_pr__get_status` does not report the PR, bind it with `mcp__ccd_pr__bind_pr` first. Never offer Auto-fix in a question or a button. While Auto-fix is on, do not poll CI and do not use `/loop`.
- Use `gh` for everything else, including `gh pr edit <number> --add-reviewer <username>`.
- Unless the repo specifies a title format, use Conventional Commits with a **lowercase** type (`feat|fix|refactor|perf|test|docs|style|build|ci|chore|revert`).
- When addressing a specific review comment, add that person as a reviewer, subject to the personal-project reviewer restriction above.

### PR descriptions

Follow the `writing-pr-descriptions` skill in every repo. Only the PostHog monorepo ships it, so elsewhere read `~/dev/posthog/.agents/skills/writing-pr-descriptions/SKILL.md`. Keep the headings from the repo's own template, if it has one.

**Reopen the skill before every edit and check the whole body, not just the part you changed.** Replace old details instead of appending new ones.

## Replying to PR comments

When fixing, preparing or maintaining my PRs, **post replies to both human and bot reviewers without waiting for a separate request**. This includes work outside a PR command. A request to check status or summarize feedback is read-only.

Confirm the target repository and PR number. Check that `gh pr view NUMBER --repo OWNER/REPO --json author --jq .author.login` matches `gh api user --jq .login` before replying automatically.

1. Check inline threads, review bodies and conversation comments for unanswered feedback. Include outdated lines and comments attached to approvals. Paginate GitHub GraphQL `reviewThreads` and check `isResolved` because REST comments omit it. Skip resolved threads, duplicates, acknowledgments and summaries with no new finding.
2. Once you verify a fix and confirm it is on the remote, reply where it was requested. Say what changed in a sentence and link the fix with `[SHORT_SHA](https://github.com/OWNER/REPO/pull/NUMBER/commits/FULL_SHA)`. For a description change, point to the updated section. For a question or a finding that doesn't apply, give the verified answer and evidence.
3. **Re-read the PR comments immediately before each post.** If someone already gave the same answer, skip it. Leave resolution to the reviewer unless I ask you to resolve threads.
4. Read back the replies on GitHub. Repeat the sweep after pushing and before reporting completion or asking to merge, even if the first pass found nothing. Flag anything still unanswered, including posting failures.

**Ask me only when the reply itself needs my judgment** about a product or policy decision, a scope change, a future commitment, a disagreement with a human reviewer or disclosure of sensitive details. Show me the full proposed reply in chat, including any tag and quote. A factual confirmation of a verified fix is fine even on a security-related PR. Do not claim an open risk is resolved.

Only inline review comments have threads. Use the top-level comment ID even when answering a follow-up.

- **Inline comment:** reply in its thread with `gh api repos/OWNER/REPO/pulls/NUMBER/comments/ROOT_COMMENT_ID/replies -f body='...'`.
- **Conversation comment or review body:** there is no thread. Post with `gh pr comment NUMBER --repo OWNER/REPO`, and write the context into the body, since nothing else ties your reply to what it answers:

  ```markdown
  @author
  > the lines being answered

  The reply.
  ```

  Keep the blank line after the quote, or the reply renders inside it. Quote only as much as it takes for the exchange to read on its own, and drop the `@` from names inside the quote so only the first line pings anyone. Group related findings from review bodies into one reply. For a bot, replace the `@author` line with a link to its comment, since a mention can set it off again.
