# ExplainGate — what you can ask for

Prefix anything below with `/explaingate` in Claude Code or `$explaingate` in
Codex. Plain language works just as well — "quiz me before I push", "help me
actually learn this repo", "what's due today?" all land in the same place.

## Modes

| Argument | What it does |
|---|---|
| *(none)* | Quiz you on the batch of work you're about to ship. The `git push` gate points here. |
| `review <pr>` | Quiz you on a PR before you approve or merge it — comprehension and critique. The merge/approve gate points here. |
| `system <name>` | Learn a codebase or service properly: a syllabus, teach-and-quiz sessions that resume across days, and a final walkthrough exam. Asks up front whether you want a one-page card, a deep doc, or to go straight to the quiz. |
| `study <path\|url\|topic>` | Absorb a document, PDF, webpage, or topic and turn it into deck cards. |
| `drill` | Run the cards that are due, always as variants rather than the original wording. |

## Modifiers

| Argument | What it does |
|---|---|
| `<n>` | Ask n questions (default 4; system and study pace themselves). |
| `system <name> card` | Go straight to the one-page system card. |
| `system <name> doc` | Go straight to the deep written explainer. |
| `system <name> quiz` | Skip the document and go straight to teach-and-quiz. |
| `drill <concept>` | Focused descent on one concept: recall → mechanism → edges → application → connection. |
| `card <topic>` | Research a topic and mint deck cards for it. |
| `card` | Regenerate the current batch's summary card and artifact. No quiz, no marker. |
| `artifact` | Regenerate the visual artifact for the current or most recent scope. No quiz, no marker. |
| `help` | This list. |

## The gates

`git push` is blocked until you have passed a batch quiz on the current `HEAD`;
a new commit invalidates the pass automatically. `gh pr merge` and
`gh pr review --approve` are blocked until you have passed a review quiz on
that PR within the last 24 hours, still pointing at its current head commit.
Comment-only reviews are never gated.

Skips stay deliberate and visible: `EXPLAINGATE_SKIP=1` for the agent-side
gate, `git push --no-verify` for the native Git hook. Every gate decision is
appended to the audit log.

## Where your state lives

Under `~/.explaingate` by default — deck, per-system profiles, study progress,
artifacts, and the audit log. Set `EXPLAINGATE_HOME` to move it, for example
onto a synced folder so your deck follows you between machines.
