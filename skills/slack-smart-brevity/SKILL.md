---
name: slack-smart-brevity
description: >-
  Compose Slack messages in Smart Brevity format: audience-first, lead with the
  news, skimmable, with an opus reviewer pass. Draft only, never sends.

  UNCONDITIONAL TRIGGER. Read before writing any Slack message, reply, thread
  response, update, or announcement on Matt's behalf, and before any call to
  slack_send_message_draft. Applies even when the request is worded "send X to
  #channel", "reply to that thread", or "let the team know". Also use when
  asked to "smart brevity" any text.

  Skip the review loop for a one-line acknowledgment or answer in an existing
  thread. A one-line ask that introduces a new topic still needs review.
---

# Slack Smart Brevity (draft only)

A Slack message should give the reader the whole point in about 10 seconds and
earn any further reading. Messages drafted from the writer's head open with
backstory and bury the ask. This skill forces the reader's-eye view.

Step order matters. Compression protects whatever the draft already emphasizes,
so audience need comes first; compression also rewrites claims, so facts get
re-checked after it, against source.

**Never send or schedule a Slack message.** Create new drafts with
`slack_send_message_draft`. Edit a saved draft only when Matt asks for a
revision. Follow the shared Slack instructions in `claude/slack.md`.

## Step 0: proportionality and register

Pick the tier before drafting. Getting this wrong is the most common failure:
broadcast furniture on a reply reads like a press release to three people who
were already talking.

**One-line acknowledgments and answers in an existing thread** skip the
review. Read what you're replying to, verify the claim, and use the right
thread.

**Thread replies** to people already in the conversation run the loop but drop
the formatting. They are the common case and they are not announcements:

- Plain prose. **No bold, no bullets, no signposts.** Two short paragraphs at
  most. The lede rule still applies, it just isn't wearing a costume.
- **Match the length of what you're answering.** A one-line question gets about
  three sentences. If the reply is visibly longer than the message it replies
  to, that is the signal to cut, not a sign the topic is rich. Four paragraphs
  under a one-line question reads as a wall however good each paragraph is.
- **Say what happened and what's next; let the reader ask for the why.** The
  explanation, the proof it worked, and who suggested the fix are things the
  writer knows, not things the reader asked. If they want the mechanism they
  will ask, and a reply that already contains it reads as a report.
- First person and conversational. "I put up a small PR for this" beats
  "Smaller version is up". Headline-ese signals broadcast; you are talking to
  colleagues who already know the backstory.
- Cut anything the linked artifact already says. If the PR title states what
  the change does, the message doesn't. Keep only what the reader cannot get by
  clicking the link.
- Tag the one person who needs to act, not everyone who posted in the thread.
  Extra mentions read as pressure and dilute the ask.
- **State the position; don't ask permission.** When Matt has a view, the
  message says it and stops. A closing "Are you good with X?" turns a position
  into a request for sign-off; the reader pushes back if they disagree.
- **Give the reason as an outcome, not a hedged history.** "decided it wouldn't
  be worth the added complexity" beats "ended up leaving it alone each time".
- **Cut contingencies nobody raised.** "If we do want X, that'd need an RFC"
  answers a hypothetical and hands the reader a second topic.

**Broadcasts** to a channel get the full Smart Brevity treatment in Step 3:
bolded lede, signposts, bulleted lead-ins. The reader is not following along
and has to be caught up in one scan.

Incident comms keep the broadcast format but skip Step 5; speed serves the
reader there. Never skip Step 4, since wrong numbers in incident comms compound
the incident.

## Step 1: gather context

- Thread reply? Read it first with `slack_read_thread`. Never draft a reply from
  memory of a thread you have not read this session.
- New channel message? Skim with `slack_read_channel`. Tone and prior context
  live there.
- Work out what readers know from the destination thread. For a new topic,
  assume this is their first encounter with the case. A support ticket, a
  private chat with Matt, or a discussion in another channel is background for
  the writer. Introduce whoever needs help by their relationship to the case
  and say what happened that makes this audience the right one to ask. Use a
  name only if it helps the recipient act.
- Pick the placement: a channel or thread, never a DM or group DM. A new
  topic, or one that came from somewhere else (a standup, a call), goes
  top-level in the channel with an @-mention of the one person, not into an
  older thread about a different question where it gets buried.

## Step 2: reflect before drafting

One line each, to yourself:

1. Goal: inform, ask, decide, or unblock?
2. The ONE main point. Two points means two messages.
3. What the reader needs and does not already have, and what to leave out.
4. The ask, if any: who does what, by when?
5. What is awkward here (a delay, bad news, work someone else offered to do, a
   decision that overrode them)? The draft addresses it head-on, usually in the
   lede. Flagging the risk to Matt while leaving the dodge in the message is not
   a fix.
6. Am I punting something I could answer? "That's X's call", "I haven't read
   the contract", "someone should check" are lazy when the document, the code,
   or the data is reachable right now. Go read it, then write. Hand the
   decision over only after you have established the facts it turns on.
7. Is this one message or two? Different question, different audience, or a
   thread that would derail: split it. Two topics in one message is how a
   decision thread turns into a discussion. Name the split for Matt (this goes
   in the channel, that goes in the thread), don't quietly merge them.

## Step 3: draft in Smart Brevity

Formatting below is for broadcasts. On a thread reply, keep the ordering rules
(news first, ask explicit, one idea per sentence) and drop the bold, bullets,
and signposts. See Step 0.

- Line 1 carries the news, bolded. No greeting, no "just wanted to...".
- If you're asking for action, put the ask in the opening, with an owner and
  any deadline. If the reader would ask “who?” or “what happened?”, give them
  that context first.
  “A venue that sells tickets through our app moved a show to Saturday. Will
  your scanners accept the tickets already issued for Friday?”
- "Why it matters" is a question, not a slot: what changes for this reader? If
  nothing changes, drop the section.
- Bolded lead-ins on bullets. Signposts where they fit: *What happened*, *By the
  numbers*, *What's next*, *The bottom line*.
- One idea per bullet. Numbers over adjectives ("builds ran 14 min instead of 5"
  beats "much slower"). No hedges, no jargon this audience lacks.
- 150 words is the default ceiling, not the goal. A lede that owns a delay earns
  its length; compression that keeps exposition and cuts what changed for the
  reader is worse than being long. Depth, logs, and code go in a thread reply.
- Edit pass: draft, then cut roughly in half.

**Answer-only gate, run on every reply.** Take each sentence and name the
question it answers. If nobody asked it, cut it. A reply earns exactly the
sentences the other person's message calls for, plus a qualifier that changes
what they would do. Nothing else.

The failure this catches is explaining the mechanism when someone asked a
yes/no. They asked whether X happens, and the draft tells them why X happens,
how the thing works underneath, and what is being done about it. That material
is the writer's investigation, not the reader's answer. It reads as padding
even when every word is true.

    Q: "if it's still running in that check, does it always escalate to you?"
    ✅ "Yeah, only if it's been more than a few hours though."
    ❌ "Yeah, for now. There's no way to kill a run from your side, cancel is
       the only lever and it's part of what's being fixed. Only worth
       escalating if it's been going more than a few hours though."

The second answers the question in word one and then keeps going. The cut
material was mechanism nobody asked about.

Style rules that override the above:

- **No em dashes.** Rewrite the sentence; spaced hyphens are not a substitute.
- **No `~` for "approximately"**, Slack pairs single tildes into strikethrough.
  Write "about 14 min".
- **Just the facts.** No greetings, hedging, or unsolicited suggestions. Matt
  adds his own framing.
- **Use the reader's words, not the source's.** Researching a topic leaves you
  fluent in vocabulary the reader has never seen: project codenames, dataset
  names, internal shorthand picked up from a channel or repo you just read.
  None of it earns a place unless the reader already uses it. If a term needs a
  clause of explanation, it should have been a plain word instead.
- **No AI tells**: scene-setting openers, affirmations, unrequested mechanism
  explanations, closing reassurance ("hope that helps").
- **No signpost openers.** Banned outright: "The part worth flagging is",
  "Worth knowing:", "Short version:", "To be clear:", "The key thing here is".
  They announce a point instead of making it. Delete the phrase and start at
  the point; the sentence is always better.
- **Don't show your work.** The quote you looked up, the clause you read, the
  chain that got you to the answer: all cut. State the conclusion. Detail goes
  in a follow-up if someone asks for it. Investigation that survives into the
  draft is the single most reliable tell.
- **Links, not bare identifiers.** Real URLs, PR references carry the title.
- **Review asks: links over explanation.** Give each PR its link plus a link
  to the Slack thread behind it (the finding, the request, the customer ask).
  One short shared reason at most, no per-PR "why" sentence.
- **External or Slack Connect**: no internal file paths, constant names, or
  source links. Product-facing only.
- **Security threads**: draft to Matt only, never carry an unverified sub-agent
  claim into one.

## Step 4: verify against source

Compression rewrites claims. Re-check every number, count, name, date, and
quoted phrase against its source (the thread, the file, the command output),
never against the previous draft. That is how a seven becomes "six files" and
survives three versions. The reviewer only sees the draft, so facts are yours.

Then sweep for placeholders, TODOs, and lines addressed to Matt rather than the
audience ("@Pat needs to grant access first").

## Step 5: audience review (subagent)

One reviewer via the Agent tool: `subagent_type: general-purpose`, `model: opus`,
`run_in_background: false`. It stands in for the busy reader doing a fit check on
under 150 words. Its diagnosis is what you keep, so it gets a strong model. With
no subagent available, run the checklist yourself as a separate explicit pass.
Use a fresh reviewer with no conversation history. Give it the draft, the
recipient's role, and the relevant messages from the destination thread. For a
new topic, mark it as new. Leave out the source ticket, your research, and
your intended answer so the reviewer has to infer the meaning from the draft.

```
Review this draft Slack message for audience fit. Be terse and concrete.

Audience: [recipient's role and channel]
Destination thread: [relevant messages the recipient can see, or "new topic"]

Draft:
---
[draft]
---

Standard: Smart Brevity, audience first. The message serves what the reader needs.

Check in order:
1. In one sentence, say who this concerns, what happened and what the reader
   should take away or do. Flag any part you had to guess.
2. If there is an ask, is it clear in the opening, with an owner and any
   deadline? For a new topic, can you tell why this recipient can help?
3. Exactly one main point?
4. Anything the reader already knows or does not need? Quote it, say cut.
5. Jargon or missing context for THIS audience?
6. Over 150 words, or formatting Slack renders badly (# headers, single tildes
   around numbers)?
7. Is it avoiding something awkward it should address head-on (a delay,
   superseded work, an overridden offer)?
8. Placeholders, bare issue/PR numbers without links, or lines addressed to the
   sender rather than the audience?
9. Em dashes, greetings, hedges, or closing reassurance to cut?

Return your one-sentence reading, then "SHIP" or up to 5 numbered edits. For
missing context, say what you needed to know. No praise. No full rewrite.
```

## Step 6: apply and deliver

- Compare the reviewer's reading with the intended point from Step 2. If they
  guessed wrong, add the missing fact to the message before saving it.
- Apply the edits you agree with. The reviewer advises, you decide. Trust its
  diagnosis over its remedy: reviewers name what is wrong precisely, including
  social risks, but their fixes for social problems run cosmetic (add a
  compliment) where the real fix is structural (own it in the lede).
- One round only. Re-review only if the goal itself changed.
- For a revision, open the existing draft in Slack's **Drafts & sent** and use
  **Edit draft**. Keep a channel draft in its channel and a thread reply in the
  same thread. Never create a second draft for a revision. Reopen the draft to
  verify the saved text and destination.
- Print the saved text in chat with its channel and, for a reply, its thread.
- If the review or your own reflection surfaces a scope problem (wrong channel,
  an ask Matt never made, a decision that isn't yours to announce), stop and
  raise it instead of writing the draft.
- Never change the recipient, channel, or thread target as part of a brevity edit.

## Example

Intent: "let #eng-platform know CI is fixed"

Writer's-head order:

> Hey team! Quick update on the CI situation. We noticed builds taking longer
> than usual, and after some digging it turns out the cache wasn't restoring
> after last week's runner image update. I pushed a fix that should hopefully
> improve things. Let me know if you see issues! Also we should probably talk
> about pinning the runner image at some point.

Smart Brevity:

> **CI is fast again. Cache restore broke in last week's runner-image update,
> fix is live.**
>
> • **What happened:** builds ran about 14 min instead of 5 because the
> dependency cache never restored.
>
> • **What's next:** I'll propose pinning the runner image so an update can't
> silently do this again. Thread if you want in.
>
> 👀 Still seeing 6 min+ builds after a re-run? Flag it here.

Delivered as a Slack draft in #eng-platform. Matt sends it.

## Example: thread reply

Intent: "tell the thread I opened a smaller PR to replace the one that stalled"

Broadcast furniture on a reply. Three bullets, bold everywhere, two mentions:

> **Smaller version is up: [fix(onboarding): resolve step ids against the
> flow](url). Step-resolution rule only, @rafa @christiaan can you take a look?**
>
> • **What it does:** an unresolvable step self-corrects instead of spinning.
> Picking Support on its own is no longer a dead end. Checked before and after
> in a browser.
>
> • **What it leaves alone:** enable-by-default. Still open, still no owner.
>
> • **Why now:** 152 people hit that step in July, 53 never finished onboarding.
> It's been live since [#72936](url) closed on 31 Jul.

What Matt actually sent:

> I put up a small PR for this: [fix(onboarding): resolve step ids against the
> flow](url) @christiaan can you take a look?
>
> 152 people hit that step in July, 53 never finished onboarding. It's been live
> since [#72936](url) closed on 31 Jul.

What the rewrite did, and why:

- Dropped every bold and bullet. The thread had three people in it who already
  knew the bug.
- Cut "What it does" outright. The PR title says it, and it's one click away.
- Cut "What it leaves alone". That was the writer arguing a point nobody asked
  about, aimed at a reviewer who hadn't spoken yet.
- Tagged one person instead of two.
- Kept the numbers and the elapsed time. That is the only content the reader
  cannot get from the link, which is exactly why it survived.

Half the length, same ask, and it sounds like a person.

## Example: thread reply, answering "is it wider?"

Support asked why a customer's DPA sat in draft, then "can you look into it in
case it's a wider thing?" The draft answered the question and kept going:

> Re-sent it just now and the customer has already opened it. It was a wider
> thing but a small one: PandaDoc sometimes rejects our send right after telling
> us the document is ready, and nothing retried, so the document sat in draft.
> Two other DPAs were stuck the same way and are re-sent too. Rafa's right about
> the cron: the background job I added for the signing outage only checks for
> completed documents, I'll make it re-send drafts as well.

What Matt actually sent:

> Re-sent it and two other ones claude found. I'll make a pr to make the cron
> we have for checking for completed docs also re-send any stuck in draft.

78 words to 32. The proof it worked, the explanation of how PandaDoc fails,
and the nod to Rafa all went; "two other ones" already says it was wider. What
stayed was what happened and what's next.

## Example: making a case to a lead

Intent: "tell Rafa we should keep the partner's orgs on the standard free tier"

The draft, as a reply in an older thread about a different question:

> re the standup chat about a lower free tier for the partner's orgs, I think
> we should keep them on the standard free tier like any other account. We've
> gone back and forth on this a few times [with Tim](url), [in billing](url)
> and [in pricing](url) and ended up leaving it alone each time. But, if we do
> want a lower partner tier I think that'd be a pricing change with its own rfc
> per the handbook, so I'd rather not block the partner billing work on it. Are
> you good with keeping them on the standard free tier for now?

What Matt actually sent, top-level in the channel:

> @Rafa re the standup chat about a lower free tier for the partner's orgs, I
> think we should keep them on the standard free tier. We've gone back and
> forth on this a few times [with Tim](url), [in billing](url) and
> [in pricing](url) and decided it wouldn't be worth the added complexity.

- Posted top-level with one @-mention; the old thread was about billing, not
  pricing.
- Four sentences to two: the position, then the evidence.
- "ended up leaving it alone each time" became a reason: "wouldn't be worth the
  added complexity".
- The RFC contingency and the "Are you good with...?" closer both went. The
  message states a view; Rafa will say if he disagrees.
