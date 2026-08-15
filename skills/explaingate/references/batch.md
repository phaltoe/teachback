# Batch mode — shipping your own work

The human is about to push a batch of changes, usually AI-assisted. The risk
this mode closes: the code is good and the tests pass, but the understanding
lives in the AI's transcripts, not the human's head.

## Scope

In this order:

- An explicit range or ref in the arguments wins (`main..HEAD`, a sha, a file list).
- Otherwise, if `.git/explaingate/passed` exists, the batch is everything since
  that pass: `git diff $(cat .git/explaingate/passed)..HEAD` (use
  `git rev-parse --git-dir` rather than assuming `.git/`).
- Otherwise, the branch's work: `git diff $(git merge-base origin/main HEAD)..HEAD`
  (fall back to `main`, then `HEAD~5`).

Read the diff and enough surrounding code to quiz honestly. In a huge batch,
weight toward design-carrying changes — new mechanisms, changed behavior,
anything a reviewer would stop on.

## Questions

Default 4, drawn from the shared categories, weighted to what the batch
actually contains. Authorship framing: the human *owns* these changes, so
"why" questions are fair even when the reasoning originally came from the AI
— owning the change means owning the reasoning.

**Example (a batch that added cache-version eviction):**

- Mechanism: "A cached entry has the old schema version and a read comes in —
  what happens, step by step?"
- Why: "We bumped the version instead of letting the TTL roll over. What did
  that buy, and what did it cost?"
- Limits: "Does this eviction touch the weekly batch job, or only chat reads?"
- Blast radius: "If the version constant were wrong, what's the first symptom
  a user would see?"

## Pass

```bash
mkdir -p "$(git rev-parse --git-dir)/explaingate"
git rev-parse HEAD > "$(git rev-parse --git-dir)/explaingate/passed"
```

Then append the card (see SKILL.md) to the deck and render the visual artifact
defined in `artifacts.md`. Make the change mechanism, tradeoffs, boundaries,
blast radius, and the human's demonstrated answers visually dominant. Not
passed → no marker, but still render a `developing` artifact that shows what
landed, what needs another look, and how to continue; offer to re-quiz. A
closed gate is the mechanism working, not a failure state.
