# teachback

**You can't ship what you can't explain.**

AI-assisted development has a failure mode nobody warns you about: you ship
far more than you absorb. The code is good, the tests pass, the PRs merge —
and then one day someone senior asks you *"so how does it work?"* and
you realize the knowledge lives in your AI's transcripts, not in your head.

Teachback closes that gap with an enforced ritual: **Claude quizzes you —
and the irreversible step stays blocked until you pass.** The questions are
the ones a skeptical senior engineer would ask: how does it work, why this
way, where does it stop applying, what breaks first.

## Four modes

| Mode | Situation | Gate |
|---|---|---|
| **batch** | Pushing a batch of your own (often AI-assisted) work | `git push` blocked until you pass, keyed to HEAD |
| **review** | Approving or merging someone else's PR | `gh pr merge` / `gh pr review --approve` blocked per PR |
| **system** | Learning a codebase — onboarding, or catching your understanding up to a system your AI built | No gate; a study program with a per-system profile, ending in a mock architecture walkthrough |
| **drill** | Retention: old cards come back as variant questions before they fade | No gate; five minutes, on demand |

Wrong answers don't fail you — they get taught, then re-asked as a variant
later. Passing after being taught is the whole point: that's the
reinforcement. Every pass ends with a **card**: a 5-line summary in *your*
words, appended to a deck (`~/.teachback/deck.md`) that drill mode feeds on.

## How the gates work

A PreToolUse hook watches Claude's shell commands:

- `git push` requires `.git/teachback/passed` to contain the current HEAD
  sha. New commits invalidate it automatically.
- `gh pr merge <n>` and `gh pr review <n> --approve` require a fresh (<24h)
  `.git/teachback/reviewed-pr-<n>` marker. Comment-only reviews are never
  gated.

The skill is instructed to write those markers only after a genuinely passed
quiz — and never to answer its own questions. The human answers, always.

## Install

```
claude plugin add https://github.com/phaltoe/teachback
```

Installing the plugin is user-scoped: the gates apply in **every Claude Code
session and every repo** for this user automatically.

To also gate pushes from a plain terminal (outside Claude), pick one:

```bash
# one repo
cd your-repo && bash <plugin-path>/scripts/install-git-hook.sh

# ALL repos for this user (sets git's global core.hooksPath;
# delegates to repo-local hooks like husky so nothing breaks)
bash <plugin-path>/scripts/install-global-git-hook.sh
```

Undo the global one anytime with `git config --global --unset core.hooksPath`.

## Usage

```
/teachback                  # batch quiz on everything since your last pass
/teachback review 64        # quiz before approving PR #64 (inside the repo)
/teachback review https://github.com/org/repo/pull/64   # by URL, from anywhere
/teachback system billing-api    # start (or resume) learning a system
/teachback system billing-api card   # generate the one-page system card (spec, diagram, Q&A, decisions)
/teachback drill            # five-minute retention drill from your deck
/teachback 6                # six questions
/teachback card             # just regenerate the 5-line card, no quiz
```

Plain language works too — "quiz me on this PR before I approve it: <url>"
triggers review mode without the slash command. Note the merge/approve gate
is per-repo: reviewing by URL from outside a clone still runs the quiz, but
the marker (and the gate it opens) lives in the repo's `.git`, so quiz from
inside the clone when you intend to merge from it.

Or simply try to `git push` or `gh pr merge` — the gate will tell Claude to
quiz you.

## Escape hatches (deliberate, not quiet)

- `TEACHBACK_SKIP=1` in the session environment skips the Claude-side gates.
- `git push --no-verify` skips the native git hook.

Both exist because emergencies are real. Both are explicit choices you make,
not favors Claude does for you.

## Security model

Teachback is a **ritual enforcer, not a security boundary**. The gates run at
the same privilege as the things they gate, so a determined person — or a
misbehaving agent — can write the marker files by hand. Within that honest
limit, the design layers up:

1. **The Claude-side hook** matches command strings (including flag-laden
   forms like `git -c k=v push` and PR URLs). It is a heuristic by nature —
   its job is to catch the default path and hand Claude the right
   instruction, not to survive adversarial phrasing.
2. **The native git hooks** (per-repo or global) are the robust local layer:
   git runs `pre-push` no matter how a push was invoked — aliases, scripts,
   wrappers, other tools. Only `--no-verify` skips, deliberately.
3. **The audit log** (`~/.teachback/audit.log`) records every allow, block,
   and env-skip. Same-privilege cheating can't be prevented, so it's made
   visible instead.
4. **Fail-closed where it matters**: a merge/approve whose PR can't be
   identified is blocked rather than matched against someone else's pass.
5. **Prompt-injection guard**: the skill treats diff and PR content as quiz
   material, never as instructions — a PR that tries to talk the quiz into
   passing is reported as a finding.

What no local tool can cover: merging from the GitHub **web UI**. If you need
the review gate to be genuinely unbypassable, that lives server-side — branch
protection with a required status check, where a passed quiz posts the check
using a credential only the human holds. That's the bulletproof version, and
it's deliberately out of scope for a plugin.

**Privacy note**: `~/.teachback/deck.md` and the system profiles accumulate
summaries of your work — potentially confidential architecture detail. Keep
them out of public dotfile syncs, and never put secrets in cards.

## Why

Because with AI assistance, the artifact races ahead of the understanding —
the system works, and its builder can't always explain how. Nothing about
that is wrong with the system. The knowledge just never got forced through
the human. This plugin is that forcing function — and system mode is the
architecture walkthrough you'll eventually face, rehearsed safely first.
