# Workspace

## Working notes

Working files live in `~/dev/.claude/docs/`, organized by project. Project dirs (`stripe/`, `vercel/`) each hold `specs/`, `scripts/`, `drafts/`, `investigations/`; everything else goes in the top-level `specs/`, `scripts/`, `drafts/`, `investigations/`, `plans/`. Use descriptive filenames (`test_provisioning_pat.py`, not `test.py`). Drafts are ephemeral; clean them up after sending. The directory is private by default; its `README.md` has the safety policy.

## PostHog repos

**PostHog repository instructions and skills take precedence over my personal rules and commands.** Follow the checkout's `AGENTS.md` or `CLAUDE.md` and any instructions for the directories you touch. If a skill isn't loaded, read `.agents/skills/<name>/SKILL.md` in that checkout.

- My local setup for the monorepo is in `~/.claude/claude/posthog/`. Read it if it isn't already in context.
- posthog.com lives at `~/dev/posthog.com`; its setup and gotchas are in that repo's `CLAUDE.local.md`.

## PostHog production access

- **Start with `hog` for production project work.** Set `HOG_HOST` and `HOG_PROJECT_ID` for the command, run `hog whoami -o json`, and check the signed-in user, resolved host, project and scopes. Use the same target for the operation. Without a pinned project, the working directory or last login can change the target. Use `hog query run` for project HogQL. When a project receives telemetry from multiple regions, verify the producer’s region field and coverage for the event in question.
- **Keep test and staff identities separate.** Leave my plugin and test MCP logins on their test accounts. Use the separately authenticated `posthog-staff` MCP when available. On that connection, check `user-get` for `@me` and the project URL from `generate-app-url` for `/activity-logs`. Inspect only the identity, staff flag, host and project. A server name or connection status alone proves neither identity nor access. If the staff MCP is unavailable, use the verified production CLI login.
- **Project updates** use the scoped product operation. Discover it with `hog api search` and `hog api info`, then use `hog api call`, the equivalent verified MCP tool, or a documented regional REST endpoint with an authorized credential. Check the target organization or project, resource ID and required write scope, apply the requested change, and read it back. Use the project logs API for project logs.
- **Internal database reads** require the current regional datasource and permission for that use. Check the owning team's latest guidance alongside the monorepo's `querying-production-databases` and `querying-production-databases-via-metabase` skills. Before retrieving customer-specific data, apply the production database skill’s regional AI-processing consent check. For cross-team queries follow its metadata-only rules. Distinguish synced warehouse tables from live sources when freshness matters.
- **Native Postgres or ClickHouse reads.** When Metabase is permitted, discover the ID with `hogli metabase:databases --region <region>`, then use `hogli metabase:query --region <region> --database-id <id>` with bounded SQL on stdin. Use the operator's personal regional Metabase session. When a new login is needed, the operator runs `hogli metabase:login --region <region>`. Regional Grafana Explore supports authorized infrastructure investigations. Honor agent-use restrictions across clients and check source availability before querying.
- **Staff admin actions** use the regional admin console in the staff browser on Tailscale when the operation requires staff sign-in and step-up. If a repair requires a production toolbox or direct database write, prepare and validate the command for the authorized human to execute. For customer impersonation, record the reason and start read-only. Changes to the customer’s setup require explicit consent except for the incidents or harmful configurations covered by the [customer access policy](https://posthog.com/handbook/company/security#impersonating-users).
