---
description: Triage incoming GitHub review requests and identify which PRs need my judgment.
allowed-tools: Bash, Read, Grep, Glob
---

# Triage requested reviews

Find my open review requests across accessible repositories with `gh search prs --state=open --review-requested=@me`. Fetch all matches using pagination or a sufficient limit. Apply any repository, author, or date scope I give. For a new burst of notifications, check whether the PRs are still open and still request my review. Explain the cause of the burst when the PRs establish it.

For each request, check the latest commit, independent human reviews, outstanding threads, and CI. Read discussion comments as well as formal reviews. An author replying to a bot, a drive-by comment, and an automated approval each carry different information from a substantive human review. Check who was asked again after changes and whether anyone needs a decision specifically from me.

Start with PRs where I can add something. Use the single-PR workflow in `review-pr.md` in this directory for those decisions. For a PR someone already reviewed, link their review and leave follow-up with them unless I was asked for a specific decision or a fresh review. A draft, a pending specialist review, or a failing relevant check can wait. Read the changed behavior before recommending approval.

If a PR moved, verify the destination, compare the revisions, and use the source discussion as context. A previous approval can inform a recommendation on identical code. Check the destination for new findings and whether it still needs a review. For stacked PRs, judge each change against its own base.

Lead with how many need my attention and what to do first. Give the purpose and one reason for each recommendation. Group already-covered or waiting PRs compactly, with links. Put an exact question in the answer only when it would advance the review. Account for every request. For a large queue, a linked full list can carry the detail.

Report in chat. Submit approvals or comments only when I explicitly ask, using the current-head checks in the single-PR workflow.
