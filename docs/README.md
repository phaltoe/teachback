# ExplainGate documentation

ExplainGate helps you keep the speed of AI-assisted development without
outsourcing your understanding. It turns code, reviews, systems, and documents
into short conversations that test what you can explain—not what you can
recognize.

[← Project README](../README.md) · [Getting started](getting-started.md) · [Visual artifacts](visual-artifacts.md) · [Workflows](workflows.md) · [Gates and data](gates-and-data.md) · [Troubleshooting](troubleshooting.md)

## Choose your path

| I want to… | Read |
|---|---|
| Install ExplainGate and try it now | [Getting started](getting-started.md) |
| See what every session generates | [Visual artifacts](visual-artifacts.md) |
| Understand batch, review, system, study, and drill modes | [Workflows](workflows.md) |
| Know exactly when commands are blocked | [Gates and local data](gates-and-data.md) |
| Fix an installation, hook, marker, or card problem | [Troubleshooting](troubleshooting.md) |

## The mental model

```text
real material          active recall             durable result
─────────────          ─────────────             ──────────────
diff / PR / doc  ──▶  one question at a time ──▶ visual artifact
system / cards         teach missed concepts      reusable card
                       ask a fresh variant         gate evidence
                                                   spaced review
```

ExplainGate follows the same loop in every mode:

1. **Ground the session.** It reads the actual diff, pull request, codebase,
   document, or saved cards.
2. **Ask one useful question.** Questions focus on mechanisms, decisions,
   boundaries, and failure modes—not trivia.
3. **Teach gaps.** A wrong answer changes what gets taught; it does not end the
   session.
4. **Check again.** You answer a new version of the question in your own words.
5. **Make it visible.** Every completed mode creates a visual artifact.
   Shipping modes can also open a gate; learning modes save cards and progress
   locally.

## Common terms

| Term | Meaning |
|---|---|
| **Mode** | The workflow ExplainGate selects for the task: batch, review, system, study, or drill |
| **Gate** | A hook that pauses a push, merge, or approval until the matching quiz is passed |
| **Pass marker** | A small file tied to a commit or pull request; it records that the relevant quiz was completed |
| **Card** | A reusable question plus enough answer material to grade future recall |
| **Deck** | The local Markdown file containing your cards |
| **Variant** | A fresh question testing the same concept from a different angle |
| **Due card** | A card whose next scheduled review date has arrived |
| **Visual artifact** | A private, self-contained HTML explanation created after a completed session |

## A useful first session

From a repository with a branch you understand reasonably well, ask:

```text
Quiz me on this branch before I push.
```

Expect one question at a time. If you miss something, ExplainGate will teach
it and revisit it differently. That is the intended workflow—not a failure.

Continue with [Getting started](getting-started.md), or use the
[workflow guide](workflows.md) to choose another mode.
