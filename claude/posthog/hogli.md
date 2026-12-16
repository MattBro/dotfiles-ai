# hogli in agent shells

- dotfiles-ai's `bin/hogli` is a PATH shim installed to `~/.local/bin/hogli`. It walks up from `$PWD` to the nearest `hogli.yaml` and execs that checkout's own `bin/hogli`. If `hogli` is missing, run `./install.sh --bin-only` in `~/dev/dotfiles-ai`.
- `No module named 'hogli'` or `No module named 'posthog_owners'` means the venv is stale: run `uv sync --active` in that checkout.

## Local command shortcuts

| Instead of | Use |
|---|---|
| `manage.py migrate` | `hogli migrations:up`, `hogli migrations:run`, `hogli migrations:status`, `hogli migrations:sync` |
| Local `psql` / `clickhouse client` | `hogli db:pg`, `hogli db:ch` |
| `docker compose up` | `hogli docker:services:up` |
| hand-rolled docker/node pruning | `hogli doctor:disk --area docker` |

## Other commands

- **Reviewer routing**: `hogli owners:who <path>`, `hogli owners:resolve --json <paths>`, `hogli owners:unowned <prefix>`. Pick PR reviewers for the code actually touched, not one default team.
- `hogli pr:upload-image <file>` and `hogli pr:upload-video` print SHA-pinned markdown for PR bodies. The target repo is public, so never upload customer data, secrets, or internal-only screenshots.
- `hogli test:quarantine add|list|remove` parks a flaky test with a tracked entry instead of a silent skip.
- `hogli db:prime-test-db` and `hogli db:restore-schema` pull a pre-migrated schema from CI so `pytest --reuse-db` starts fast.
- `hogli dev:api-key` mints a stable local personal API key that survives `hogli dev:reset`.
- `hogli doctor`, `doctor:report`, `doctor:ports`, and `doctor:zombies` triage the dev env before hand-debugging.
