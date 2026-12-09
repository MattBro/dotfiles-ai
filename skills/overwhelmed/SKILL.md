---
name: overwhelmed
description: >-
  Triage everything on my plate when I feel overwhelmed. Scans my Claude
  sessions, Codex threads, open PRs and review requests, Slack asks and
  commitments, and today's meetings. Answers with the few things that need me
  today, what to park, and what to ignore. Use when I say "/overwhelmed", "I'm
  overwhelmed", "too much going on", "what's on my plate", or "what should I
  focus on". Not for a briefing on one session (use catch-up) or a look back
  over a date range (use work-review).
---

# Overwhelmed

I run this when too much is in flight to hold in my head. The goal is relief
through clarity: a short list of what needs me today, and explicit permission
to stop carrying the rest. Every claim must trace to something you checked.
This skill only reads. It changes nothing without my yes.

## 1. Gather

Run the inventory script first. `<skill-dir>` is the directory that holds this
`SKILL.md`, with symlinks resolved.

```bash
python3 <skill-dir>/scripts/inventory.py
```

It prints my Codex threads from the last 7 days with the last reply of each
unread one, my open PRs with draft, review, CI and conflict state, and the PRs
that wait on my review. Add `--claude-transcripts` when the session tool below
is not available.

Then gather these in parallel:

- **Claude sessions.** In the Claude desktop app, call `list_sessions` with a
  limit of 80. Note each session's `state` (`needs_input`, `unread`,
  `working`), its PR number and its PR state. Ignore this session's own row.
- **Slack asks.** Search for messages that mention me in the last 5 days,
  newest first. Use my Slack user ID as the keyword; the Slack search tool's
  description names it. Read 2 or 3 pages. For each ask from a person, read
  the thread to the end and check whether I already answered.
- **Slack commitments.** Search my own messages from the last 3 days. Collect
  promises ("I'll", "will do", "I'm starting on", "still need to") and lists
  of remaining work.
- **Priority changes.** Read today's top-level posts in my team's channel.
  Look for anything that reorders the whole list: an incident, a freeze, a
  mandate, a deadline. One of these can make most of the list parkable.
- **Meetings.** Call Granola `search_meetings` from today to tomorrow. Its
  `upcoming_meetings` come from my work calendar. The Google Calendar
  connector shows my personal calendar, not work.
- **Waiting agents.** Read the last reply of each unread Codex thread (the
  script prints it). Do the same for Claude sessions in `needs_input` or
  `unread` state that belong to live work. A finished agent often waits on
  one click for a production change it stopped halfway.

Do not read every transcript. Titles, states and PR states settle most items.

## 2. Check before you sort

- **A closed PR is not done.** Find where the work went. It may have moved to
  another repository or to a replacement PR with the same title.
- **A `needs_input` session is not urgent by itself.** If its PR merged or
  closed, or it was a test run, it is clutter.
- **An urgent Slack ask may already be resolved.** Read the whole thread
  before you list it.
- **A half-done production change outranks almost everything.** That covers a
  rotation, rollout, migration or deploy that an agent paused midway.

## 3. Sort every open loop into one bucket

1. **Today.** At most 5, in order. Something is blocked on me, a production
   change is half done, a security or incident item names me, or a person
   asked me directly and has no answer.
2. **This week.** Promises I made with no deadline today, and my PRs that wait
   for review.
3. **Park.** Real work that today's priorities push out. Name each item so I
   can stop carrying it. Name the meeting where I can confirm the call.
4. **Done or safe to ignore.** Resolved incidents, merged work, stale bot PRs,
   test-run sessions. Count the sessions I can archive.
5. **Think about.** At most 2 questions. Pick a decision that would make
   several items moot, or a pattern in how my work is spread: many parallel
   sessions on one area, repeated status checks, PRs opened faster than they
   get reviewed.

If no single fact shrinks the pile, say so. Then pick the 3 items that matter
most.

## 4. Write the answer

Write the full triage to a markdown file and show it to me. Then give the
short version in chat, under 250 words.

Never write the file inside a git repository, because some of my repositories
are public. If the session folder is not in a repository, use it. Otherwise,
use `plans/` in the working-notes folder from my workspace rules.

```markdown
**TL;DR:** {what's open, in counts}. But {the one fact that shrinks it}. {N} things need you today.

**Next on the calendar:** {the next 1 or 2 work meetings, and what to use them for}

## Today, in this order
1. **{Verb phrase}.** {Why it's first, in one sentence.} {The single next action.} [link]

## This week, not today
- **{Item}.** {One line.} [link]

## Parked
- {Item} [link], {item} [link]. Confirm at {meeting}.

## Done, or safe to ignore
- **{Item}.** {One line.}

## Worth thinking about
- **{Question}.** {One or two sentences.}
```

Style:

- Open with the true fact that makes the pile smaller. No praise, pep talk or
  therapy language.
- Give each item one line and a link to its PR, thread or session. In files,
  link Claude sessions with the `link` field from `list_sessions`.
- Say what you could not verify, for example "I couldn't confirm the rotations
  finished."
- Gloss every codename and ticket ID on first use.
- Follow my Slack, git and secrets rules. Never echo a secret value.

## 5. Offer one relief action

End with one offer: the action that removes the most noise.

- Archive the finished and test-run sessions. List them by title, and archive
  only after I say yes.
- Draft a Slack update that says what I'm parking. Use the
  `slack-smart-brevity` skill, and save it as a draft only.
- Stop a session that is still working on parked work.
