---
description: Brief me on this whole session as if I remember nothing - TL;DR, what you need from me, then goal, done, and in flight, in under 200 words. Use when I say "catch me up" or ask about the session as a whole ("where we at now?", "what are you doing?", "what do you need from me?", "where were we?"), especially after a resume. Not for a question about one item, a go-ahead, a command, or a background-task notice.
allowed-tools: Bash, Read
---

# Catch Me Up

Two situations trigger this, and both get the same treatment:

1. **I walked away mid-session** and came back with no memory of what was said.
2. **I resumed this session cold** - hours or days later, possibly one of many agents I'm juggling. I don't know what this agent is doing, what its goals are, what it has done, or what it's waiting on.

Either way: I have NOT been following along. Do not answer like a collaborator who saw your last message. Answer like you're handing off to a new stakeholder who needs the full picture in 30 seconds.

## When not to brief

Use this format only when I ask about the session as a whole. Answer these directly, in plain words, without the briefing:

- **A question about one item:** "where we at with the RFC?", "should we just merge it?". Answer that item.
- **A go-ahead or an instruction:** "ship it", "merge both", "archive that session". Do it.
- **A system reminder, background-task notice, or sub-agent report** with no question from me.

If one message asks about the whole session and also asks for other work, brief first, then do the work.

## Source the briefing

Work from the conversation context you already have, including any compaction summary. Do not re-read the jsonl transcript.

If the context is thin (long-resumed sessions often carry only a summary), reconstruct the current state from the environment instead of guessing:

- `git status`, `git log --oneline -10`, `git diff --stat` if the session touched code
- Current branch, whether it's pushed, and any associated PR (`gh pr view` if one likely exists)
- Background processes, agents, or workflows still running - mention them so I know they're alive
- Recently modified files if git doesn't tell the story

Skip checks that add no signal. If the session never touched code, don't run git.

## Repeat briefings

If you already gave me a briefing in this session, write only what changed since then:

- **TL;DR** of the change.
- **What I need from you:** the full current list, including earlier asks I have not answered.
- **Since last time:** only items that moved - newly done, newly blocked, newly in flight.

Skip Goal unless it changed. If you cannot tell what the last briefing said, for example after a compaction, write a full briefing.

## Output format

Keep the whole briefing under 200 words, not counting URLs. If it does not fit, cut "Done so far" first. The asks go before the history because they are the part I act on.

```markdown
**TL;DR:** {one sentence - what this session is for and the single most important thing right now}

### What I need from you
1. **{Decision}** - A: {tradeoff}. B: {tradeoff}. I recommend A: {one line of why}.
2. {Input you're blocked on, phrased as a choice I can answer in a word}
{Number every item so I can reply "1 yes 2 B". If you're not blocked, write "Nothing - next I will {concrete action}." Do not invent decisions to fill this.}

### Goal
{1 sentence. The high-level objective, stated as if I never said it myself. If the work drifted: "Started on X, now on Y."}

### Done so far
- {at most 5 bullets, one line each, most important first; link the PR instead of describing it}

### In flight / not closed out
- {uncommitted changes, unpushed branches, running processes, unsent drafts, half-finished edits}
- {skip this section if nothing is pending}
```

## Style rules

- **Assume zero memory.** No "as you'll recall", no "as we discussed". I do not recall.
- **Gloss every name on first use.** That covers codenames and shorthand invented during the session ("the v2 approach", "option B"), ticket IDs, and internal component names. Write "ENG-412 (the invoice retry bug)", not "ENG-412". I never saw the naming happen.
- **Show what you ask me to approve.** If an ask is to send, merge, or sign off on something, quote its key line or link it, so I don't have to ask "what's the message?".
- **Name files, PRs, commits, and IDs explicitly.** Not "the file we were editing" - `path/to/file.py:42`. Not "the PR" - title and URL.
- **Outcomes, not play-by-play.** I don't need how we got here, I need current state and next step.
- **Flag anything forgotten that bites.** Running processes, an unsent draft, an unpushed branch, a question of yours I never answered.
- **Distinguish verified from assumed.** If "done" means "code written but never run", say that.
- **Drop the AI tells.** No "Great, here's a recap!", no "Let me know if you'd like more detail."
- **No em dashes.** Use hyphens or rewrite.
- **If the session is genuinely empty or trivial**, say that in one line. Don't pad.

## When the conversation is long

If there have been multiple distinct threads, give each finished thread one line in "Done so far" and call out the current thread explicitly. Don't summarize every tangent - focus on the live work.
