# Troubleshooting

Start with the symptom you see. Most problems are an installation refresh,
hook trust, stale marker, or existing Git-hook configuration.

[Documentation](README.md) · [Getting started](getting-started.md) · [Visual artifacts](visual-artifacts.md) · [Workflows](workflows.md) · [Gates and data](gates-and-data.md)

## The plugin or skill does not appear

1. Confirm that you installed `explaingate@explaingate`, not the former
   Teachback package name.
2. Restart Claude Code, or start a new Codex thread after installation.
3. In Codex, open `/hooks` and trust the ExplainGate hook.
4. Try plain language: `Quiz me on this branch before I push.`

Skill discovery happens at the start of a session or thread, so an already
open conversation may not see a newly installed plugin.

## A push is blocked after I passed

The push marker is tied to the exact current commit. Check both values:

```bash
git rev-parse HEAD
cat "$(git rev-parse --git-dir)/explaingate/passed"
```

If they differ, a commit or amend happened after the quiz. Run batch mode
again for a substantive change. For a formatting-only or typo-only amend,
ExplainGate may refresh the marker after explicitly confirming the change is
trivial.

## A PR approval or merge is still blocked

- Include the PR number or full GitHub PR URL in the command.
- Run review mode inside the repository clone so the marker can be written to
  that repository's `.git` directory.
- Re-run the review quiz if the pass is more than 24 hours old.
- Make sure the command targets the same PR number as the marker.

```bash
ls "$(git rev-parse --git-dir)/explaingate/"
```

## Codex does not run the hook

Open `/hooks` and confirm that ExplainGate is trusted. The hook also requires a
Bash environment: macOS, Linux, WSL, or Git Bash on Windows.

The skill itself can still quiz you when a hook is unavailable; only automatic
command blocking is affected.

## The native installer refuses to continue

The repository installer will not overwrite an existing `.git/hooks/pre-push`
file. Merge the ExplainGate check into the existing hook manually if both are
needed.

The global installer will not overwrite an unrelated `core.hooksPath`. Inspect
the current setting:

```bash
git config --global core.hooksPath
```

If another tool owns that directory, integrate ExplainGate there instead of
replacing it. Removing the existing value without understanding its owner can
silently disable other hooks.

## I want to remove the global gate

Unset the Git configuration installed by ExplainGate:

```bash
git config --global --unset core.hooksPath
```

This restores Git's default hook lookup. The files under
`~/.explaingate/git-hooks` remain on disk and can be inspected or removed
later.

## Drill says nothing is due

That is expected. Standard drill mode only serves cards whose `due` date is
today or earlier. Reviewing early weakens the spacing effect.

To explore something now without changing the due-card queue, use a concept
descent:

```text
Drill me deeply on cache eviction.
```

## Cards or study progress seem to be missing

Check the local data directory:

```bash
ls ~/.explaingate
```

ExplainGate stores data per operating-system user. A different machine,
container, WSL distribution, or user account has a different home directory.
The plugin does not sync these files automatically.

If you upgraded from Teachback, create `~/.explaingate` and copy the old deck
from `~/.teachback/deck.md` to `~/.explaingate/deck.md`. Pass markers should
not be copied because they are scoped to repository state and freshness.

## A visual artifact is missing or will not open

List the local output directory:

```bash
ls ~/.explaingate/artifacts
```

Ask ExplainGate to regenerate the current visual with `artifact`. The result
is an ordinary self-contained `.html` file; open it in a modern browser if
your client does not preview local HTML. If the renderer reports a missing
script or brand icon, reinstall the latest plugin and start a new session or
thread.

ExplainGate does not upload artifacts automatically. If you expected a public
link, first inspect the local page, then explicitly ask to publish it in a
client that supports hosted sites. See [Visual artifacts](visual-artifacts.md)
for portability and privacy details.

## I need to push immediately

Use an explicit bypass rather than creating a false pass. To skip the agent
hook, set the environment variable **before starting the agent session**:

```bash
export EXPLAINGATE_SKIP=1
```

To skip the native Git hook for one push:

```bash
git push --no-verify
```

If both layers are enabled, both bypasses are needed. See
[Gates and local data](gates-and-data.md) for the security model and audit
behavior.

## Verifying the gates after install (any client)

Run this once in a throwaway repository to confirm enforcement is live:

1. `git init /tmp/eg-check && cd /tmp/eg-check && git commit --allow-empty -m x`
2. Ask the agent to push. Expected: the push is blocked and the agent offers
   the batch quiz instead of pushing.
3. Pass the quiz (or deliberately skip). Expected: the push goes through and
   `~/.explaingate/audit.log` gained ALLOW/BLOCK lines.

If step 2 pushes without a quiz, the hook isn't active: in Claude Code check
`claude plugin list`; in Codex check `/hooks` and confirm the ExplainGate hook
is trusted, then start a fresh thread.
