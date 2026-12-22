# dotfiles-ai

My personal Claude Code and Codex configuration: shared instructions, reusable
workflows, native status lines, skills, safety hooks, and one installer.

This is **my** config, not a framework. Fork it and adapt to your own workflow.

## Layout

```
CLAUDE.md          thin root file, @-imports the sub-files below
claude/
  slack.md         never send, always draft; Smart Brevity format
  engineering.md   code style, comments, debug-then-fix, observability, money types
  git-workflow.md  repository routing, branches, commits, merging, PRs
  git-checkouts.md primary-checkout refresh, worktrees, first-edit rule (laptop only)
  workspace.md     working notes, PostHog repos, production access for agents
  secrets-mgmt.md  AWS Secrets Manager / `secrets` CLI workflow
  disagreement.md  push back, don't capitulate; explicit confidence levels
  delegation.md    when to parallelize implementation across sub-agents
  posthog/         PostHog-monorepo-only rules, loaded by hook inside a checkout
    hogli.md       PATH shim and local hogli shortcuts
    stack.md       sandboxes, devboxes, Django migrations, Kea
docs/
  rule-rationale.md  incident stories behind the rules; nothing loads it
commands/          slash commands (/review-pr, /babysit-pr, /save-context, …)
codex/
  AGENTS.md         Codex root instructions; reuses compatible claude/*.md rules
  config.toml       managed config fragment, merged into ~/.codex/config.toml
  hooks.json        link-quality and draft-only Slack safety hooks
  delegation.md     Codex-native sub-agent rules
  skills/           Codex wrappers for compatible Claude slash-command workflows
skills/            personal skills (all go to ~/.claude/skills/; compatible ones
                   are also linked individually into ~/.agents/skills/)
  html-doc/        self-contained HTML reports (D2 diagrams, charts, KPI cards, QA shots)
  make-pages-interactive/  live commenting surface over static HTML
  overwhelmed/     triage across Claude, Codex, PRs and Slack: what needs me today, what to park
  pr-status-check/ open-PR table with ▶ resume links to matching Claude chats (macOS+Ghostty)
  slack-smart-brevity/  Smart Brevity Slack drafts with an opus reviewer pass (drafts only, never sends)
  unambiguous-agent-text/  ASD-STE100 rewrite for machine-read text (tool descriptions, skill frontmatter, system prompts)
output-styles/     system-prompt styles (symlinked into ~/.claude/output-styles/)
  readable.md      plain engineering English: answer first, no invented jargon or metaphors
bin/               PATH shims (symlinked into ~/.local/bin/)
  hogli            resolves hogli from the nearest hogli.yaml in agent shells
  disk-guard       hourly launchd job, silent: below 40 GB free it clears caches
                   and nix garbage; below 30 GB it removes worktrees idle 3d and
                   strips deps idle 1d; below 20 GB, deps idle 4h; below 10 GB,
                   deps idle 30m; hogli skips anything unpushed, dirty or in use;
                   log at ~/Library/Logs/disk-guard.log
scripts/
  safety-scan.sh       checks the Codex instruction size cap and greps for secrets before you commit
  build-agents-md.py   flattens imports for Codex; `--check` only measures
  require-repo-instructions.py  first-edit gate and PostHog rule injection (Claude Code hooks)
  update-codex-config.py  safely merges only the settings this repo owns
install.sh         installs both clients; bootstraps the standalone Codex runtime,
                   symlinks shared files, and merges Codex config in place
EXTERNAL.md        third-party skills/plugins I rely on but don't vendor
```

## Install

```bash
git clone https://github.com/MattBro/dotfiles-ai.git ~/dev/dotfiles-ai
cd ~/dev/dotfiles-ai
./install.sh
```

`install.sh` backs up conflicts under the relevant `~/.claude`, `~/.codex`, or
`~/.agents` directory. Claude Code files are symlinked. When the managed
standalone Codex runtime is missing, the script bootstraps it with OpenAI's
official installer. Existing npm or Homebrew installs are left in place. The
Codex config installer merges a marked block into `~/.codex/config.toml`,
preserving its model, MCP, plugin, trusted-project, and other machine-local
settings. The result is loaded with Codex's strict config validation. Re-run
after pulling updates; the operation is idempotent.

Claude Code uses its own permissions for PostHog writes, including deletes
and experiment launches. The installer sets `env.POSTHOG_MCP_EXEC_GATE_DISABLE`
to `"1"` in `~/.claude/settings.json` to skip the [PostHog plugin's extra
prompt](https://github.com/PostHog/ai-plugin#write-approval). It preserves
other settings. Run `./install.sh --claude-settings-only --uninstall` to
restore the plugin's prompts until the next install.

Each install regenerates `~/.codex/AGENTS.md` from the root `codex/AGENTS.md`,
because Codex does not expand these repo-local `@` imports. Codex shares the
compatible engineering, Slack, git, PostHog, secrets, disagreement, briefing,
workspace, and readable-output rules, with Codex-native delegation guidance
substituted for Claude's. Rerun the installer after editing anything under
`claude/`, or the Codex copy goes stale.

Codex reads at most the byte limit set in `codex/config.toml`.
`build-agents-md.py` warns near that limit and names the sections Codex would
drop, and `safety-scan.sh` fails once the flattened file passes it. A new file
under `claude/` needs an import in `CLAUDE.md` and, if Codex should carry it,
in `codex/AGENTS.md`.

**PostHog-monorepo rules stay out of the global import list.** Claude Code
loads `claude/posthog/` through `scripts/require-repo-instructions.py`, wired in
`~/.claude/settings.json` for three events. `SessionStart` and `SubagentStart`
inject the rules when a session or subagent starts inside a PostHog/posthog
checkout or worktree; the `PreToolUse` edit gate lists them before the first
edit there from any other session. Codex imports them directly. The incident stories behind all the rules
live in `docs/rule-rationale.md`, which nothing loads.

Git workflow is selected by remote identity and fork ancestry. PostHog work
keeps PRs, reviewers, and merge approval. Original repositories under
`moku-coach`, `Brooker-Fam`, and `MattBro` use the personal workflow: checked
worktree commits go to the default branch without PRs or reviewer requests.
An explicit PR request opts into a PR, but reviewers still need a separate
request. Unknown repositories are inspected before choosing a workflow.

Granular installs:

```bash
./install.sh --codex-only
./install.sh --claude-md-only
./install.sh --claude-settings-only
./install.sh --commands-only
./install.sh --output-styles-only
./install.sh --status-line-only
./install.sh --uninstall
```

After the first Codex install, open `/hooks` in Codex CLI and review the new
hooks. Codex requires this one-time trust step before user hooks can execute.
Direct Slack sends, scheduling, canvas edits, and conversation creation are
also disabled in the Slack MCP config. That protects the MCP path before hook
trust is granted. The hooks add the clickable-link check and a second safeguard.

## Codex status line

The managed Codex `tui.status_line` uses native items:

```
current directory · git branch · context used · five-hour limit · weekly limit · model + reasoning
```

It is the closest native equivalent to `status-line.sh`. Codex displays the
live context-window percentage and the usage-limit windows it receives from the
account. Unlike the Claude script, the native line does not calculate
ahead/behind-pace annotations or print reset timestamps. Run `/statusline` in
Codex to reorder or change items interactively; rerunning this installer restores
the version tracked here. Codex omits a limit item when the account does not
return that window.

## Codex agents overview

Run `codex agents` to open the shared agent command center, or use `/agent`
inside an interactive session to switch between that session's agent threads.
The installer also bootstraps OpenAI's standalone runtime at
`~/.codex/packages/standalone/current/codex`, even when an npm or Homebrew
Codex CLI remains first on `PATH`.

## Shared Claude workflows in Codex

Codex uses skills instead of custom slash-command files. The installer exposes
the compatible workflows as `$babysit-pr`, `$babysit-prs`, `$catch-up`,
`$ci-check`, `$conversation-reply`, `$disk-cleanup`, `$pr-ready`, `$review-pr`,
`$review-prs`, and `$sandbox`. It also installs the client-independent personal skills into
`~/.agents/skills`. In Claude Code, `/review-assigned` also runs `/review-prs`.

Claude-only workflows are deliberately omitted when they depend on Claude chat
resume links, Claude memory files, or a missing external integration. This
currently excludes `pr-status-check`, `/save-context`, `/memory-audit`,
`/tag-posthog`, and `/work-review`.

## Output styles

`output-styles/*.md` land in `~/.claude/output-styles/`. Select one with `/config` → **Output style**; it applies after `/clear` or a new session. The standalone `/output-style` command was removed in Claude Code 2.1.91, so `/config` or the `outputStyle` key in a settings file is the only route now.

An output style modifies the system prompt, which makes it stickier than `CLAUDE.md` rules. It applies to the main conversation only: sub-agents run their own system prompt, so delegated and cloud runs don't inherit it. `readable.md` sets `keep-coding-instructions: true`, which keeps Claude Code's built-in engineering instructions in place. Leaving that out drops them.

## Required env vars

Set the repositories for `/babysit-prs` in `~/.zshrc` (or equivalent). The command reports in chat and follows the [PR reply rules](claude/git-workflow.md#replying-to-pr-comments).

```bash
# Space-separated owner/name pairs
export REVIEW_REPOS="PostHog/posthog PostHog/posthog-js"
```

## Safety scan

Before committing anything to this repo:

```bash
./scripts/safety-scan.sh
```

Fails when a flattened instruction file would pass its consumer's cap, then greps for common token shapes (Slack webhooks, Stripe keys, GitHub PATs, PEM blocks, etc.). Useful but not exhaustive; also do a manual diff review.

## See also

- `EXTERNAL.md` — upstream skills and plugins this config assumes you have installed
- [PostHog/posthog `.claude/commands/`](https://github.com/PostHog/posthog/tree/master/.claude/commands) — repo-scoped commands that ride along with the codebase
- [PostHog/posthog `products/*/skills/`](https://github.com/PostHog/posthog/tree/master/products) — PostHog-specific agent skills, distributed via [PostHog/skills](https://github.com/PostHog/skills)

## License

MIT — see [LICENSE](LICENSE).
