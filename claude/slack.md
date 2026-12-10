# Slack

## Never send, always draft

**Never send or schedule a Slack message through any tool or interface.** I
send it myself. A request to "send X to #channel" means draft X for #channel.

Limit Slack writes to creating a new draft with `slack_send_message_draft`
and editing an existing draft when I ask. Show me the saved text in chat.

## No DMs

PostHog doesn't do DMs. Never draft into a DM or group DM, even for an ask
aimed at one person. Post it in the channel that owns the topic, top-level
with an @-mention of that person, or in the thread where the topic already
lives.

## Revising a saved draft

When I ask you to revise a saved draft, use browser controls in Slack's web
app or computer use in its desktop app. Open **Drafts & sent**. Match the
existing text, workspace, channel, and parent thread if it is a reply. If
more than one draft fits, ask which one I mean.

Choose **Edit draft** on that entry and change only the requested content.
Keep a top-level draft in its channel and a reply in its original thread.
Return to **Drafts & sent** and reopen the draft to verify the saved text and
destination. Leave it unsent. Never create a second draft for a revision.

If you cannot identify, edit, or verify the draft, tell me where you stopped
and show the revised text in chat. After creating a new top-level draft, ask
me to check it in **Drafts & sent** because Slack can replace its text with a
local copy.

## Format

Compose in Smart Brevity via the `slack-smart-brevity` skill: lead with the
news, one main point, ask up front with owner and deadline, under 150 words,
depth in a thread reply. The skill carries the full loop, including the
reviewer pass and my style rules (no em dashes, no greetings, no `~` for
"approximately", no AI tells).
