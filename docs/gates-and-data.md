# Gates and local data

ExplainGate makes understanding the normal path before a push, merge, or
approval. It is a deliberate workflow constraint, not a security sandbox.

[Documentation](README.md) · [Getting started](getting-started.md) · [Visual artifacts](visual-artifacts.md) · [Workflows](workflows.md) · [Troubleshooting](troubleshooting.md)

## What the gate checks

| Command | Required evidence | When it becomes stale |
|---|---|---|
| `git push` | `.git/explaingate/passed` contains the current `HEAD` SHA | Immediately after a new commit |
| `gh pr merge <n>` | `.git/explaingate/reviewed-pr-<n>` exists and matches the PR's current head commit | After 24 hours, or as soon as the PR gains new commits |
| `gh pr review <n> --approve` | `.git/explaingate/reviewed-pr-<n>` exists and matches the PR's current head commit | After 24 hours, or as soon as the PR gains new commits |
| Comment-only PR review | Nothing; it is not gated | Not applicable |

When GitHub cannot be reached, the head-commit comparison is skipped and the
24-hour freshness rule alone decides — the gate keeps working offline.

Pass markers are written only after the matching quiz is completed. A pull
request number or full URL makes the target explicit; an approval with no
resolvable PR fails closed rather than borrowing another PR's pass.

## Two layers of coverage

### Agent hook

The plugin's `PreToolUse` hook notices normal `git push`, `gh pr merge`, and
approval commands run by the coding agent. When a pass is absent or stale, it
blocks the command and tells the agent which mode to run.

This layer improves the conversational experience, but command matching is
heuristic.

### Native Git hook

The optional pre-push hook is run by Git itself. It covers ordinary terminal
pushes, aliases, scripts, and commands that the agent hook does not recognize.

Choose one scope:

- `scripts/install-git-hook.sh` installs it in the current repository.
- `scripts/install-global-git-hook.sh` uses Git's global `core.hooksPath`.

Neither installer overwrites an existing hook configuration. The global hook
delegates to repository-local hooks so tools such as Husky or Lefthook can
still run.

## What ExplainGate stores

Everything is local and human-readable.

| Path | Contents |
|---|---|
| `.git/explaingate/passed` | Commit SHA for the latest passed batch quiz |
| `.git/explaingate/reviewed-pr-<n>` | Evidence of a recent review quiz for PR `<n>` |
| `~/.explaingate/deck.md` | Spaced-repetition cards and scheduling state |
| `~/.explaingate/systems/<name>.md` | System syllabus and session progress |
| `~/.explaingate/studies/<name>.md` | Progress through a long document or topic |
| `~/.explaingate/artifacts/<timestamp>-<mode>-<name>.html` | Self-contained visual record of a completed session |
| `~/.explaingate/audit.log` | Agent-hook allow, block, and environment-skip events (self-rotating: the most recent ~1000–2000 events are kept) |

Cards, profiles, and artifacts may contain confidential implementation details. Keep
`~/.explaingate` out of public dotfile repositories, and never store secrets,
credentials, tokens, or customer data in ExplainGate output. Artifacts stay
local unless you explicitly approve publishing or uploading one.

## Spaced-repetition state

Cards begin in box 1 and are due the next day. Clean recall advances them
through intervals of 1, 3, 7, 21, and 45 days. A miss resets the card to box 1
and makes it due tomorrow. Two clean recalls at box 5 retire the card.

Drill mode is the only workflow that changes scheduling state. If no cards are
due, it stops instead of reviewing early.

## Explicit bypasses

When urgency genuinely outweighs the learning workflow:

- `EXPLAINGATE_SKIP=1` bypasses the agent-side command gate for that
  environment.
- `git push --no-verify` bypasses the native Git hook.

The agent-side environment skip is recorded in the audit log. Bypasses are
visible by design; ExplainGate should never manufacture a pass marker to hide
one.

## Security boundary

ExplainGate runs with the same local privileges as the command it watches. A
determined user or misbehaving agent can edit marker files or phrase a command
to avoid heuristic matching. It also cannot stop a merge performed in the
GitHub web interface.

For organization-level enforcement, use branch protection and a required
status check backed by server-side verification. ExplainGate complements
those controls by testing human understanding; it does not replace them.
