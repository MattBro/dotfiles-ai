# Slack

## Never send, always draft

**Never send or schedule a Slack message through any tool or interface.** I
send it myself. A request to "send X to #channel" means draft X for #channel.

Limit Slack writes to creating a draft with `slack_send_message_draft`.

## No DMs

PostHog doesn't do DMs. Never draft into a DM or group DM, even for an ask
aimed at one person. Post it in the channel that owns the topic, top-level
with an @-mention of that person, or in the thread where the topic already
lives.

## Agree the text, then save once

Show me the final text in chat with its channel and any thread. Save it only
after I approve the wording, and save exactly what I approved. Then ask me to
check it in **Drafts & sent**, because Slack can replace its text with a local
copy.

Slack's MCP cannot list, edit, or delete drafts. To revise a saved draft, show
me the new text in chat and ask me to delete the old draft. After I approve the
text and confirm the deletion, save a new draft to the same channel or thread.
Never edit or delete a draft through a browser or the desktop app.

If saving fails with `attached_draft_exists`, nothing was saved. Show me the
text and ask me to delete the unsent draft in that channel or thread.

## Format

Compose in Smart Brevity via the `slack-smart-brevity` skill: lead with the
news, one main point, ask up front with owner and deadline, under 150 words,
depth in a thread reply. The skill carries the full loop, including the
reviewer pass and my style rules (no em dashes, no greetings, no `~` for
"approximately", no AI tells).
