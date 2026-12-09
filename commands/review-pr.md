---
description: Explain what one pull request changes and recommend whether to approve, ask a question, wait, or skip.
allowed-tools: Bash, Read, Grep, Glob, Agent, WebSearch, WebFetch
---

# Review a pull request

Use the supplied PR URL, number, or branch. With no argument, use the current branch's PR. The usual question is whether Matt needs to act. Keep the review read-only unless Matt explicitly authorizes a GitHub action.

## Read the change

1. Get the PR's current state, draft status, base, head SHA, review requests, reviews, conversation and checks. Read the current diff against its declared base. For a stack, describe only what this layer adds.
2. Explain who sees a change and what they can do afterward. Follow the changed code and its relevant tests far enough to check that claim. Use surrounding code at the head SHA when a caller, boundary or failure path affects the decision.
3. Read the relevant review threads, including replies, resolution and whether the line is outdated. Identify feedback from other human reviewers separately from automated findings and the author's own replies. Verify any concern you rely on against the current diff. Link an existing thread when it already covers the point.
4. If Matt has reviewed before, check the commit he reviewed and what changed afterward. For an explicit re-review request, inspect that delta and the disposition of his earlier feedback. An earlier approval alone doesn't settle a fresh request.

Keep the default pass narrow. When Matt explicitly asks for a deep review, investigate the change and its dependencies in the requested depth.

## Give one recommendation

Lead with the recommendation and a link to the PR. Give one sentence on the change and the fact that decides the call.

- **Approve** when the change makes sense and the diff and relevant tests support its intended behavior.
- **Ask** when a specific product decision, contract or failure case needs the author's input or a change. Give the question Matt could ask, or link the open discussion that already asks it.
- **Wait** when a pending fix, dependency, check or requested specialist review could change the verdict. Name what would make the PR worth revisiting.
- **Skip** when Matt has nothing left to do, including when another human has substantively reviewed the change and owns follow-up. A fresh request after changes or a decision specifically for Matt deserves a look.

Mention CI or another review only when it affects the decision. Green checks and bot approvals alone don't justify approval. If evidence is missing, say what you couldn't verify and how it affects the recommendation.

## Submit a review only when authorized

Show any proposed comment to Matt before posting. A request for a recommendation authorizes no GitHub writes. Use only the review action Matt authorizes. Comment permission alone covers a neutral comment.

Immediately before submitting, reread the PR head, current comments and relevant diff. Drop anything fixed or already raised. If the head moved, review the intervening changes before approving, and recheck each proposed comment against the new head. If the recommendation or wording changes, show Matt the revision and wait for fresh authorization.

For line-specific feedback, submit one inline comment per issue on its current diff line. Keep each under 600 characters and write the observed consequence and the requested change. For a general product question, use the review body. Use one request with a JSON file so GitHub receives the comments as an array.

```bash
gh api "repos/$REPO/pulls/$PR_NUMBER/reviews" --method POST --input "$review_file"
```

Set `commit_id` to the reviewed SHA and `event` to the authorized action (`APPROVE`, `REQUEST_CHANGES`, or `COMMENT`). Each inline comment needs `path`, `line`, `side`, and `body`. Verify the line and side against the diff hunk. Remove the temporary review file after submission.
