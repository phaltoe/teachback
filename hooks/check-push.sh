#!/bin/bash
# PreToolUse gate: block `git push`, `gh pr merge`, and approving PR reviews
# until the relevant teachback quiz has passed.
# Exit 0 = allow, exit 2 = block (stderr is shown to Claude).

set -u

input=$(cat)

command=$(printf '%s' "$input" | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
print(data.get("tool_input", {}).get("command", ""))
' 2>/dev/null) || exit 0

[ -n "$command" ] || exit 0

if [ "${TEACHBACK_SKIP:-0}" = "1" ]; then
    exit 0
fi

block() {
    cat >&2
    exit 2
}

git_dir=$(git rev-parse --git-dir 2>/dev/null) || exit 0

# --- git push -> batch gate, keyed to HEAD ---
if printf '%s' "$command" | grep -qE '(^|[;&|[:space:]])git([[:space:]]+-[^[:space:]]+|[[:space:]]+-C[[:space:]]+[^[:space:]]+)*[[:space:]]+push([[:space:]]|$)'; then
    head_sha=$(git rev-parse HEAD 2>/dev/null) || exit 0
    marker="$git_dir/teachback/passed"
    if [ -f "$marker" ] && [ "$(cat "$marker" 2>/dev/null)" = "$head_sha" ]; then
        exit 0
    fi
    block <<'MSG'
Teachback gate: this push is blocked because the current HEAD has not been
explained yet. Run the teachback skill in BATCH mode — quiz the HUMAN on this
batch of changes (do not answer the questions yourself); the gate opens when
they pass. A deliberate human skip is TEACHBACK_SKIP=1.
MSG
fi

# --- gh pr merge / gh pr review --approve -> review gate, keyed to PR number ---
if printf '%s' "$command" | grep -qE '(^|[;&|[:space:]])gh[[:space:]]+pr[[:space:]]+(merge|review[[:space:]].*--approve)'; then
    pr=$(printf '%s' "$command" | grep -oE 'pr[[:space:]]+(merge|review)[[:space:]]+[0-9]+' | grep -oE '[0-9]+' | head -1)
    if [ -n "$pr" ]; then
        marker="$git_dir/teachback/reviewed-pr-$pr"
    else
        marker=$(ls -t "$git_dir"/teachback/reviewed-pr-* 2>/dev/null | head -1)
    fi
    if [ -n "${marker:-}" ] && [ -f "$marker" ]; then
        # Fresh within 24h: a stale review pass shouldn't approve new commits.
        if [ -n "$(find "$marker" -mmin -1440 2>/dev/null)" ]; then
            exit 0
        fi
    fi
    block <<'MSG'
Teachback gate: approving or merging this PR is blocked because the HUMAN has
not passed a review quiz on it. Run the teachback skill in REVIEW mode — quiz
them on the PR's diff (comprehension + critique; do not answer the questions
yourself); the gate opens when they pass. A deliberate human skip is
TEACHBACK_SKIP=1.
MSG
fi

exit 0
