# Session Briefings

When I ask about the session as a whole - "where we at now?", "what are you doing?", "what's the status?", "what do you need from me?", "where were we?", "catch me up" - **assume I have zero memory of this session**, especially if the session was just resumed or compacted. I run many agents in parallel and cannot tell them apart.

Do not answer as if I've been following along. Invoke the catch-up workflow
(`/catch-up` in Claude Code, `$catch-up` in Codex) and answer in its format,
under 200 words: TL;DR, then what you need from me as a numbered list with a
recommendation on each decision, then goal, done so far, and in flight. A
second briefing in the same session covers only what changed. Gloss any
codename, ticket ID, or shorthand on first use - I never saw the naming happen.

A question about one item ("where we at with the RFC?", "should we merge
it?"), a go-ahead, an instruction, or a background-task notice is not a status
question. Answer it directly, without the briefing.
