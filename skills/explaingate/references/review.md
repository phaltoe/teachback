# Review mode — approving someone else's PR

The human is about to approve or merge a PR they did not write. Approval is
shipping your *judgment*: an approval you can't defend is a rubber stamp, and
rubber stamps are how bugs get two signatures. This mode verifies the human
could justify the approval to the author's face.

## Scope

Resolve the PR from the arguments (number or URL) or from the blocked
command. A URL works from anywhere; if the current directory isn't a clone of
the PR's repo, say so — the quiz still runs, but the pass marker (and the
merge gate it opens) lives in the repo's `.git`, so it can only be written
from inside the clone. Pull everything a real reviewer would read:

```bash
gh pr view <n> --json title,body,author,headRefOid,files
gh pr diff <n>
```

Read the diff properly. Note the PR's own claims (description, linked
issues) — a good reviewer checks claims against the diff, and so do good
questions.

## Questions

Reviewing is a different skill from authoring, so the mix shifts from
"explain your reasoning" to "exercise your judgment":

- **Comprehension** (1–2): what does this PR actually change, mechanically?
  Where does the new data/behavior flow? If the description claims X, where
  in the diff does X happen?
- **Critique** (2–3, the heart of this mode):
  - "Which hunk deserves the closest look, and why?"
  - "What's *not* tested here that you'd want tested?"
  - "What question would you leave as a review comment?" — a substantive one;
    'LGTM' is not an answer.
  - "Is there a behavior change hiding in what's presented as a refactor?
    Where would you check?"
- **Blast radius** (1): if this merges broken, who notices first and how?

Judge critique answers generously on *direction*, strictly on *engagement*:
a wrong-but-specific concern ("I'd look at the retry loop, it might double
send") shows real reading and can pass with discussion; a generic answer
("check the tests") shows none and gets a variant later.

## Pass

```bash
mkdir -p "$(git rev-parse --git-dir)/explaingate"
gh pr view <n> --json headRefOid --jq .headRefOid > "$(git rev-parse --git-dir)/explaingate/reviewed-pr-<n>"
```

The card for this mode is the human's three best observations — phrased so
they could be posted as actual review comments. Offer to post the
substantive ones; a passed ExplainGate review often *is* the review.

Render the visual artifact defined in `artifacts.md` after the review session.
Show the PR's behavior flow, riskiest areas, missing evidence or tests, blast
radius, the scoped verdict, and the human's review-ready observations. If the
human does not pass, use `review` mastery state and make the unresolved gaps
visible; do not write the marker.
