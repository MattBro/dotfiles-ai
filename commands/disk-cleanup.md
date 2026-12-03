---
description: Diagnose a slow or full Mac and reclaim disk space top-down by reclaim value, checking memory first, protecting unpushed/dirty/live work, and asking once before removing worktrees
allowed-tools: Bash, Read, Edit, Write
---

# Disk Cleanup

Find what's eating disk and reclaim it. Work top-down: biggest reclaim first.

**Run autonomously except for one ask.** Execute every cache, Docker, Nix and dependency step without asking. Worktree removal (§2) is the exception: build the full removal list, show it in one message, and remove after the user's yes. Claude Code's auto-mode classifier denies bulk `git worktree remove` without that yes, so asking up front saves a blocked turn. The guards below are not confirmation gates; they are correctness checks that prevent *data loss*, and they always apply:

- Never destroy unpushed/uncommitted/detached-HEAD work (see §2). Removing a worktree is safe because the branch ref survives — but a dirty working tree or detached HEAD is not on any ref, so preserve those first.
- Never `rm -rf` a registered worktree; never `git push --all`; never force-push; never `--no-verify`.
- Only clean Chrome/Google caches while Chrome is closed.

Within those guards, delete freely and report what you did in the final summary (§7).

The hourly `disk-guard` launchd job (`bin/disk-guard`) already runs the regenerating steps (update installers, brew, uv, Nix, pnpm) below 40 GB free, removes worktrees idle 3 days below 30 GB, and strips deps from worktrees idle 1 day, 4 hours and 30 minutes below 30, 20 and 10 GB, all through hogli's unpushed/dirty/in-use guards. Stripping deps is the lever that frees real space: most of a worktree's `du` size shares blocks with the pnpm and uv stores. Read `~/Library/Logs/disk-guard.log` first; if it ran in the last few hours, skip §5 and §6 and go straight to the judgement calls.

## First: is the slowness memory, not disk?

"Computer is slow" is often memory pressure, which disk cleanup does not fix. Check before cleaning:

```bash
uptime
sysctl vm.swapusage
memory_pressure | tail -1
ps -Ao pid,rss,etime,command -m | head -10
```

High load, swap in the gigabytes, and a few multi-GB processes (parallel `tsc`/`mypy` runs from agent sessions are the usual culprits) mean memory is the cause. Say so in the first message and name the processes, their owners and how long they have run. Don't kill another session's processes without asking. Continue with the cleanup anyway when free disk is low: swap lives on the Data volume and fails when it fills.

## 0. PostHog checkouts: let hogli do the bulk work first

Before hand-rolling anything, run the two commands that already know PostHog's
layout. They reclaim most of what `~/dev` holds, and they protect unpushed work:

```bash
hogli worktrees:clean --before 2w --mode deps --dry-run   # strip node_modules/build, keep code
hogli worktrees:clean --before 4w --mode full --dry-run   # remove whole worktrees
hogli doctor:disk --dry-run                               # flox-logs, docker, python, dagster,
                                                          # node-artifacts, rust, pnpm-store, git
```

Review each `--dry-run`, then re-run without it (add `-y` for autonomy).
`worktrees:clean` skips worktrees with uncommitted or unpushed work by default,
which satisfies the §2 guard. Narrow `doctor:disk` with `--area <name>` when only
one bucket is large. Then continue below for everything outside a PostHog
checkout.

## 1. Current state — find the real free space

On macOS, `df -h /` reports the read-only system snapshot and **lies about free space**. The volume under pressure is the Data volume.

```bash
df -h /System/Volumes/Data 2>/dev/null || df -h /
du -sh "$HOME/dev" "$HOME/Library/Application Support" "$HOME/Library/Caches" "$HOME/.claude" /nix 2>/dev/null | sort -rh
docker system df 2>/dev/null
du -sh "$HOME/OrbStack" 2>/dev/null
```

Report free space and rank the buckets by size. The usual heavy hitters, in descending reclaim value:

1. Git worktrees on merged branches (§2)
2. Stale Docker / OrbStack sandbox containers + volumes (§3)
3. Duplicate repo clones (§4)
4. Nix store with no garbage collection (§5)
5. App caches and stale update installers (§6)

## 2. Git worktrees — usually the biggest `~/dev` win

Worktrees accumulate fast (one per branch/PR/sandbox) and each carries its own `node_modules`, `.venv`, build artifacts — often 3-5 GiB apiece. Dozens of them is normal.

```bash
cd "$HOME/dev/<main-repo>"
git worktree list | wc -l
git worktree list
```

**Key fact that makes this safe and autonomous:** `git worktree remove` deletes only the working-tree directory — the **branch ref survives** in the shared `.git`. So removing a worktree never loses committed work, even unpushed commits; you can always `git worktree add` it back later. The only things that *are* lost are (a) uncommitted changes in a dirty tree and (b) commits reachable only from a **detached HEAD**. Preserve those, reclaim everything else.

**Detecting merged branches: do NOT trust `git branch --merged`.** Repos that squash-merge PRs (e.g. PostHog) rewrite history, so a merged branch is *not* an ancestor of master and `--merged` misses it entirely. Use the PR state from GitHub instead:

```bash
cd "$HOME/dev/<main-repo>"
git fetch origin --quiet
gh pr list --state all --limit 300 --author "@me" --json headRefName,state,number > /tmp/my_prs.json
# map each worktree branch -> PR state (MERGED / CLOSED / OPEN / NO_PR)
git worktree list --porcelain | awk '/^branch /{sub("refs/heads/","",$2); print $2}' | sort -u | while read -r b; do
  st=$(jq -r --arg b "$b" '.[]|select(.headRefName==$b)|"\(.state) #\(.number)"' /tmp/my_prs.json | head -1)
  echo "$b -> ${st:-NO_PR}"
done
# per-worktree dirty / detached / recently-touched check:
for wt in $(git worktree list --porcelain | awk '/^worktree/{print $2}'); do
  head=$(git -C "$wt" symbolic-ref -q --short HEAD || echo "DETACHED")
  dirty=$(git -C "$wt" status --porcelain | grep -vE 'frontend/dist|node_modules' | head -1)
  touched=$(stat -f '%Sm' -t '%Y-%m-%d %H:%M' "$(git -C "$wt" rev-parse --git-dir)/index")
  echo "$wt | $head | dirty:${dirty:+yes} | index:$touched"
done
```

Disposition. Build the list from these rules, show it once with sizes, then remove on the user's yes:

- **Touched in the last 24 hours** (index mtime) **or a process has it as cwd** → keep, PR or not. A live agent session may be working there before it has opened a PR; `hogli worktrees:clean --dry-run` prints the cwd list.
- **MERGED or CLOSED PR** → remove the worktree (`--force`). Branch + origin retain the code.
- **OPEN PR** → keep (active work).
- **NO_PR, on a branch** → remove the worktree; the branch ref preserves any local commits. (Agent/babysit/temp leftovers like `.claude/worktrees/*`, `babysit-*`, `agent-*` are the bulk here.)
- **Dirty working tree** on a branch you're removing → if the diff is only build artifacts (`frontend/dist`, `node_modules`), `--force` is fine; if there are tracked source edits or untracked source/test files, save `git diff HEAD --binary` and the untracked files to `~/dev/.claude/docs/investigations/worktree-rescue-<date>/<name>/` first, then remove.
- **Detached HEAD** → rescue first: `git -C "$wt" branch rescue/<name>`, then remove.

Removed worktrees free less than `du` shows: their `node_modules` and `.venv` share disk blocks with the pnpm and uv stores (hardlinks or APFS clones), so only blocks nothing else references come back.

```bash
git worktree unlock <path>          # if locked, before removing
git worktree remove --force <path>  # removes dir even with build artifacts; branch ref stays
git worktree prune                  # clean up dangling refs after
```

Never `rm -rf` a *registered* worktree (it leaves dangling refs — use `git worktree remove`). An already-orphaned/unregistered dir under a worktree container *is* fine to `rm -rf`, followed by `git worktree prune`. Never `git push --all` (it can resurrect branches deleted on origin).

## 3. Docker / OrbStack — the largest single pool

OrbStack's on-disk size is dominated by Docker volumes. `docker system df` shows "reclaimable" low because volumes attached to **existing** containers don't count — the win is removing stale **containers** so their volumes free up.

```bash
docker system df
docker ps -a --format '{{.Names}}\t{{.Status}}\t{{.Image}}' | sort
```

PostHog sandboxes (`bin/sandbox`) are per-branch full-stack envs — each is a heavy set of containers + volumes. Prunes only touch *stopped* containers and *unattached* volumes, so a running sandbox is never affected. A container stopped in the last 24 hours is still in use, though (a local billing DB stopped between sessions, say), and removing it orphans its data volume for the volume prune. So remove stopped containers by stop time, not with `docker container prune`, whose `until` filter checks creation time:

```bash
docker builder prune -af              # build cache — regenerates
docker image prune -af                # dangling + unreferenced images
cutoff=$(date -u -v-24H +%Y-%m-%dT%H:%M:%S)
docker ps -aq --filter status=exited --filter status=created | while read -r id; do
  finished=$(docker inspect -f '{{.State.FinishedAt}}' "$id" | cut -c1-19)
  [[ "$finished" < "$cutoff" ]] && docker rm "$id"
done
docker volume prune -a -f             # volumes attached to NO container — see -a note below
```

**`docker volume prune` gotcha:** without `-a` it removes only *anonymous* volumes. Named volumes (most sandbox data: postgres, clickhouse, kafka) survive even when orphaned. After removing stopped containers, their named volumes are orphaned — `docker system df` will still show a large "RECLAIMABLE" volume figure. Run `docker volume prune -a -f` to actually reclaim them. Order matters: remove containers *first*, then prune volumes, or the volumes stay pinned.

Caveat the autonomy: removing containers stopped more than a day ago destroys any sandbox you'd paused but intended to resume (it's recreatable from the branch, just slow). Note in the final report which containers went.

Note: `docker system df` and prunes can take 30-60s and the daemon may be slow to first respond if the OrbStack VM was idle-stopped. Don't use `timeout` (absent on macOS); run in the background or use `gtimeout` if you need a budget. The real OrbStack disk lives in `~/Library/Group Containers/*orbstack/data/data.img.raw` (a sparse file — `ls -lah` over-reports; trust `docker system df` for actual usage). `du "$HOME/OrbStack"` can hang on the virtiofs mount — avoid it.

## 4. Duplicate repo clones

Large monorepos accumulate full clones (`repo`, `repo-code`, `repo-2`, `repo-x`) alongside worktrees — each can be tens of GiB. A second full clone is often redundant with worktrees off the primary.

```bash
du -sh "$HOME/dev/"*/ 2>/dev/null | sort -rh | head -20
```

Before deleting any clone, **check for unpushed work**:

```bash
cd "$HOME/dev/<repo>"
git status --short
git for-each-ref --format='%(refname:short) %(upstream:short) %(upstream:track)' refs/heads/ \
  | awk '$3 ~ /ahead/ || ($2 == "" && $3 == "")'
```

A second clone is only redundant if it has **no unique unpushed branches and a clean tree** — then remove it. If it carries its own branches with no upstream (a side project, a long-lived experiment), it is *not* a duplicate; keep it and note its size in the report. A clone checked out on an unfamiliar branch with its own worktrees is the classic "looks redundant, isn't" trap — verify before deleting.

### Monorepo elephants (inside a clone)

```bash
du -sh "$HOME/dev/<repo>/".git "$HOME/dev/<repo>"/{rust/target,node_modules,.venv} 2>/dev/null | sort -rh
```

- **`rust/target/`** — Cargo artifacts, 50-60 GiB when present. If cargo runs behind flox, `rm -rf rust/target` (a bare `cargo clean` outside the flox env won't find it). Safe to clear autonomously.
- **`node_modules/`, `.venv/`, `.flox/` in the *active* main clone** — leave these. They're recreatable but the rebuild is slow and you'd be kneecapping the repo the user works in daily. (Worktree copies of these go automatically when the worktree is removed in §2 — that's the intended reclaim.)
- **`.git/`** — the shared object store. If `git fetch`/`gc` warns about "too many unreachable loose objects" or a stale `.git/gc.log`, run `rm -f .git/gc.log && git gc --prune=now` (drops the loose objects; background it on a large repo). `--aggressive` shrinks more but is much slower — skip unless space is desperate.

## 5. Nix store

The flox/nix store at `/nix` never garbage-collects on its own and grows unbounded.

```bash
du -sh /nix 2>/dev/null
nix-collect-garbage -d          # removes all unreferenced store paths
```

Safe — it only drops paths no current generation references. Active flox/nix envs are untouched.

## 6. App caches and stale update installers — trivially safe

```bash
# Stale Sparkle/ShipIt update installers (downloaded, already applied) — all apps:
du -shc "$HOME/Library/Caches/"*ShipIt* 2>/dev/null | tail -1
rm -rf "$HOME/Library/Caches/"*ShipIt*

# Package manager caches (regenerate on next use):
brew cleanup -s
pnpm store prune
yarn cache clean 2>/dev/null
(cd "$HOME" && uv cache prune)   # posthog pins a newer uv than ~/.local/bin, so run it outside the repo

# Other regenerating caches:
rm -rf "$HOME/Library/Caches/ms-playwright"   # re-downloads browsers on next install
rm -rf "$HOME/Library/Caches/node-gyp"
```

Deep-dive the rest before touching:

```bash
du -sh "$HOME/Library/Caches/"*/ 2>/dev/null | sort -rh | head -15
du -sh "$HOME/Library/Application Support/"*/ 2>/dev/null | sort -rh | head -15
```

- **Chrome/Google** (Caches + App Support, often 10+ GiB combined): only clean while **Chrome is closed** — deleting a live profile corrupts it.
- **Claude / Slack / Spotify / Figma App Support**: large but live app data, not cache. Don't delete; mention size only.

## 7. Final report

Show before/after free space on the Data volume, per-step reclaimed amounts, and anything still large that wasn't touched (with why).

## Rules

**Autonomous except one ask.** Work top-down, biggest reclaim first, and execute each step; the one pause is a single yes for the worktree removal list (§2). The rules below are data-loss guards, not confirmation gates:

- Detect merged branches by **PR state** (`gh pr list`), never `git branch --merged` — squash-merge defeats ancestry checks.
- Removing a worktree keeps its branch ref, so merged/closed/no-PR worktrees are safe to reclaim, except any touched in the last 24 hours or used as a process's cwd. Before removing, preserve only the two things that *aren't* on a ref: a **dirty tree** (copy real source/test edits to `~/dev/.claude/docs/investigations/` first; build artifacts like `frontend/dist`/`node_modules` need no saving) and a **detached HEAD** (`git branch rescue/<name>` first).
- Always `git worktree remove` (with `--force`/`unlock` as needed), never `rm -rf`, for *registered* worktrees. An already-orphaned/unregistered dir may be `rm -rf`'d, then `git worktree prune`.
- Docker: prune build cache and images freely; remove only containers stopped more than 24 hours ago (by `State.FinishedAt`); then `docker volume prune -a -f` to catch orphaned named volumes.
- Leave the active main clone's `node_modules/.venv/.flox`; clear `rust/target` and worktree-local copies freely.
- Never `git push --all`; never force-push; never `--no-verify`.
- Only clean Chrome/Google caches when Chrome is closed.
- Keep: open-PR worktrees, the main checkout, and any second clone with its own unpushed branches.
- Report everything done in §7, memory findings included.
