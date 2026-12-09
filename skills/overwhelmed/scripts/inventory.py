#!/usr/bin/env python3
import argparse
import json
import re
import sqlite3
import subprocess
import time
from datetime import datetime
from pathlib import Path

HOME = Path.home()
CODEX_DIR = HOME / ".codex"
CODEX_SCRATCH = HOME / "Documents" / "Codex"
CLAUDE_PROJECTS = HOME / ".claude" / "projects"
TEMP_PROJECT_PREFIXES = ("-private-var-folders-", "-private-tmp-", "-tmp-")
TRANSCRIPT_TAIL_BYTES = 2_000_000
SKIPPED_PROMPT_PREFIXES = (
    "<command-",
    "<local-command",
    "Caveat:",
    "[Request interrupted",
    "This session is being continued from a previous conversation",
    "<side-sessions-event>",
    "<task-notification>",
    "<ci-monitor-event>",
)

PR_QUERY = """
query {
  mine: search(query: "is:pr is:open author:@me archived:false", type: ISSUE, first: 100) {
    issueCount
    nodes { ... on PullRequest {
      number title isDraft updatedAt mergeable reviewDecision
      repository { nameWithOwner }
      commits(last: 1) { nodes { commit { statusCheckRollup { state } } } }
    } }
  }
  asked: search(query: "is:pr is:open review-requested:@me archived:false", type: ISSUE, first: 100) {
    issueCount
    nodes { ... on PullRequest {
      number title isDraft updatedAt
      author { login }
      repository { nameWithOwner }
    } }
  }
}
"""


def when(epoch):
    return datetime.fromtimestamp(epoch).strftime("%a %b %d %H:%M")


def clip(text, limit):
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def short_path(path):
    path = path or ""
    if "/scratch-workspaces/" in path:
        return "(app scratch folder)"
    home = str(HOME)
    return "~" + path[len(home) :] if path.startswith(home) else path


def codex_db():
    candidates = sorted(
        CODEX_DIR.glob("state_*.sqlite"),
        key=lambda p: int(re.sub(r"\D", "", p.stem) or 0),
    )
    return candidates[-1] if candidates else None


def last_codex_reply(rollout_path):
    last = None
    try:
        with open(rollout_path, errors="replace") as fh:
            for line in fh:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                payload = entry.get("payload") or {}
                if (
                    entry.get("type") == "event_msg"
                    and payload.get("type") == "agent_message"
                ):
                    last = payload.get("message") or last
                elif (
                    entry.get("type") == "response_item"
                    and payload.get("type") == "message"
                    and payload.get("role") == "assistant"
                ):
                    text = "".join(
                        part.get("text", "")
                        for part in payload.get("content", [])
                        if isinstance(part, dict)
                    )
                    if text.strip():
                        last = text
    except (OSError, TypeError):
        return None
    return last


def print_codex(days, reply_chars):
    print(f"## Codex threads, last {days} days")
    db_path = codex_db()
    if not db_path:
        print("(no Codex state database found)\n")
        return
    since = int(time.time()) - days * 86400
    try:
        db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        rows = db.execute(
            """
            select coalesce(nullif(t.name, ''), t.title), t.cwd, t.updated_at, t.rollout_path,
                   r.first_unread_turn is not null
            from threads t left join thread_read_receipts r on r.thread_id = t.id
            where t.thread_source = 'user' and t.archived = 0 and t.updated_at > ?
            order by t.updated_at desc
            """,
            (since,),
        ).fetchall()
    except sqlite3.Error as exc:
        print(f"(could not read {db_path.name}: {exc})\n")
        return
    unread = sum(1 for row in rows if row[4])
    print(f"{len(rows)} threads, {unread} unread\n")
    for title, cwd, updated_at, rollout_path, is_unread in rows:
        place = (
            ""
            if (cwd or "").startswith(str(CODEX_SCRATCH))
            else f" | {short_path(cwd)}"
        )
        marker = "UNREAD " if is_unread else ""
        print(f"- {when(updated_at)} | {marker}{clip(title, 90)}{place}")
        if is_unread and rollout_path:
            reply = last_codex_reply(rollout_path)
            if reply:
                print(f"    last reply: {clip(reply, reply_chars)}")
    print()


def print_github():
    print("## GitHub")
    try:
        result = subprocess.run(
            ["gh", "api", "graphql", "-f", f"query={PR_QUERY}"],
            capture_output=True,
            text=True,
            timeout=90,
            check=True,
        )
        data = json.loads(result.stdout)["data"]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as exc:
        print(f"(gh query failed: {exc})\n")
        return

    mine = data["mine"]
    print(f"### My open PRs ({mine['issueCount']})")
    for pr in sorted(mine["nodes"], key=lambda p: p["updatedAt"], reverse=True):
        commits = pr["commits"]["nodes"]
        rollup = commits[0]["commit"]["statusCheckRollup"] if commits else None
        flags = [
            "draft" if pr["isDraft"] else "ready",
            f"ci={(rollup or {}).get('state', 'none').lower()}",
            f"review={(pr['reviewDecision'] or 'none').lower()}",
        ]
        if pr["mergeable"] == "CONFLICTING":
            flags.append("conflict")
        print(
            f"- {pr['repository']['nameWithOwner']}#{pr['number']} | {', '.join(flags)}"
            f" | updated {pr['updatedAt'][:10]} | {pr['title']}"
        )

    asked = data["asked"]
    print(f"\n### Waiting on my review ({asked['issueCount']})")
    for pr in sorted(asked["nodes"], key=lambda p: p["updatedAt"], reverse=True):
        author = (pr.get("author") or {}).get("login", "?")
        draft = " | draft" if pr["isDraft"] else ""
        print(
            f"- {pr['repository']['nameWithOwner']}#{pr['number']} | by {author}{draft}"
            f" | updated {pr['updatedAt'][:10]} | {pr['title']}"
        )
    print()


def prompt_text(message):
    content = (message or {}).get("content")
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        text = "\n".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        )
    else:
        return None
    text = re.sub(
        r"<system-reminder>.*?</system-reminder>", "", text, flags=re.S
    ).strip()
    if not text or text.startswith(SKIPPED_PROMPT_PREFIXES):
        return None
    return text


def transcript_tail_lines(path):
    with open(path, "rb") as fh:
        fh.seek(0, 2)
        size = fh.tell()
        fh.seek(max(0, size - TRANSCRIPT_TAIL_BYTES))
        data = fh.read()
    lines = data.decode("utf-8", errors="replace").splitlines()
    return lines[1:] if size > TRANSCRIPT_TAIL_BYTES else lines


def epoch_of(timestamp):
    try:
        return datetime.fromisoformat(timestamp.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return None


def read_claude_transcript(path):
    title, cwd, last_prompt, last_at = None, None, None, None
    for line in transcript_tail_lines(path):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        kind = entry.get("type")
        if kind == "custom-title":
            title = entry.get("customTitle") or title
        if entry.get("cwd"):
            cwd = entry["cwd"]
        if kind not in ("user", "assistant") or entry.get("isSidechain"):
            continue
        last_at = epoch_of(entry.get("timestamp")) or last_at
        if kind == "user" and not entry.get("isMeta"):
            last_prompt = prompt_text(entry.get("message")) or last_prompt
    return title, cwd, last_prompt, last_at


def print_claude(days, limit):
    print(f"## Claude Code transcripts, last {days} days")
    since = time.time() - days * 86400
    sessions = []
    for path in CLAUDE_PROJECTS.glob("*/*.jsonl"):
        if (
            path.parent.name.startswith(TEMP_PROJECT_PREFIXES)
            or path.stat().st_mtime < since
        ):
            continue
        title, cwd, last_prompt, last_at = read_claude_transcript(path)
        if last_prompt and last_at and last_at > since:
            sessions.append((last_at, title, cwd, last_prompt))
    sessions.sort(key=lambda s: s[0], reverse=True)
    print(f"{len(sessions)} sessions with a prompt in the window\n")
    for last_at, title, cwd, last_prompt in sessions[:limit]:
        label = clip(title, 70) if title else "(untitled)"
        print(f"- {when(last_at)} | {label} | {short_path(cwd)}")
        print(f"    last prompt: {clip(last_prompt, 160)}")
    if len(sessions) > limit:
        print(f"(showing {limit}; pass --limit to see more)")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Print my open loops: Codex threads, open PRs, review requests, "
        "and optionally Claude Code transcripts."
    )
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--reply-chars", type=int, default=600)
    parser.add_argument(
        "--claude-transcripts",
        action="store_true",
        help="Also list Claude Code transcripts, for when the desktop session tool is unavailable.",
    )
    parser.add_argument(
        "--limit", type=int, default=40, help="Most Claude transcripts to list."
    )
    args = parser.parse_args()

    print(f"# Inventory at {datetime.now().strftime('%a %b %d %H:%M')}\n")
    print_codex(args.days, args.reply_chars)
    print_github()
    if args.claude_transcripts:
        print_claude(args.days, args.limit)


if __name__ == "__main__":
    main()
