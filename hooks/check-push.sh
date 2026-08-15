#!/bin/bash
# PreToolUse gate: block `git push`, `gh pr merge`, and approving PR reviews
# until the relevant ExplainGate quiz has passed.
# Exit 0 = allow, exit 2 = block (stderr is shown to the coding agent).
#
# This is the UX layer, not the enforcement layer: it matches command strings
# heuristically, so a determined caller can phrase around it. Real local
# enforcement is the native git pre-push hook (scripts/install-*.sh), which
# git runs no matter how a push was invoked. Every decision here is appended
# to the audit log so bypasses are at least visible.

set -u

EG_HOME="${EXPLAINGATE_HOME:-$HOME/.explaingate}"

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

audit() {
    mkdir -p "$EG_HOME" 2>/dev/null || return 0
    {
        printf '%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "$(printf '%s' "$command" | head -c 200 | tr '\n\t' '  ')" >> "$EG_HOME/audit.log"
        if [ "$(wc -l < "$EG_HOME/audit.log")" -gt 2000 ]; then
            tail -n 1000 "$EG_HOME/audit.log" > "$EG_HOME/audit.log.tmp" && mv "$EG_HOME/audit.log.tmp" "$EG_HOME/audit.log"
        fi
    } 2>/dev/null || true
}

if [ "${EXPLAINGATE_SKIP:-0}" = "1" ]; then
    audit "SKIP-ENV"
    exit 0
fi

block() {
    audit "BLOCK"
    cat >&2
    exit 2
}

git_dir=$(git rev-parse --git-dir 2>/dev/null) || exit 0

# The hook runs in the session's directory, but the command may target another
# repo via `cd <path> && git push` or `git -C <path> push`. A pass in ANY repo
# the command plausibly targets opens the gate — checking only the session
# repo gates cross-repo pushes against the wrong marker.
pass_in_dir() {
    local d="$1" gd hs
    gd=$(git -C "$d" rev-parse --absolute-git-dir 2>/dev/null) || return 1
    hs=$(git -C "$d" rev-parse HEAD 2>/dev/null) || return 1
    [ -f "$gd/explaingate/passed" ] && [ "$(cat "$gd/explaingate/passed" 2>/dev/null)" = "$hs" ]
}

candidate_dirs() {
    printf '.\n'
    printf '%s\n' "$command" | grep -oE '(^|[;&|])[[:space:]]*cd[[:space:]]+[^;&|[:space:]]+' | sed -E 's/.*cd[[:space:]]+//'
    printf '%s\n' "$command" | grep -oE 'git[[:space:]]+-C[[:space:]]+[^[:space:]]+' | sed -E 's/.*-C[[:space:]]+//'
}

# Matches `git ... push` with any mix of leading flags: -C <path>, -c k=v,
# --flag, --flag=value. Still a heuristic — the native git hook is the layer
# that cannot be phrased around.
GIT_PUSH_RE='(^|[;&|[:space:]])git([[:space:]]+-[Cc][[:space:]]+[^[:space:]]+|[[:space:]]+--?[^[:space:]]+)*[[:space:]]+push([[:space:]]|$)'

if printf '%s' "$command" | grep -qE "$GIT_PUSH_RE"; then
    while IFS= read -r d; do
        [ -n "$d" ] || continue
        if pass_in_dir "$d"; then
            audit "ALLOW-PUSH"
            exit 0
        fi
    done <<EOF
$(candidate_dirs)
EOF
    block <<'MSG'
ExplainGate: this push is blocked because the current HEAD has not been
explained yet. NOTE: the ENTIRE command was rejected, including any steps
before the push (add, commit, marker writes) — run those as their own command
first, then push separately. To open the gate: run the ExplainGate skill in
BATCH mode — quiz the HUMAN on this batch (do not answer the questions
yourself, and never write the marker without a completed quiz). A deliberate
human skip is EXPLAINGATE_SKIP=1, set by the human outside this session.
MSG
fi

if printf '%s' "$command" | grep -qE '(^|[;&|[:space:]])gh[[:space:]]+pr[[:space:]]+(merge|review([[:space:]][^;&|]*)?--approve)'; then
    # PR number: bare digits after merge/review, or from a GitHub PR URL.
    pr=$(printf '%s' "$command" | grep -oE '(merge|review)[[:space:]]+[0-9]+' | grep -oE '[0-9]+' | head -1)
    if [ -z "$pr" ]; then
        pr=$(printf '%s' "$command" | grep -oE '/pull/[0-9]+' | grep -oE '[0-9]+' | head -1)
    fi
    if [ -z "$pr" ]; then
        # Fail closed: an unresolvable PR must not inherit another PR's pass.
        block <<'MSG'
ExplainGate: cannot tell which PR this approval/merge targets, so it is
blocked. Re-run the command with an explicit PR number or full PR URL. If the
HUMAN has not passed a review quiz on that PR yet, run the ExplainGate skill in
REVIEW mode first.
MSG
    fi
    marker="$git_dir/explaingate/reviewed-pr-$pr"
    if [ -f "$marker" ] && [ -n "$(find "$marker" -mmin -1440 2>/dev/null)" ]; then
        # The marker stores the PR head sha from quiz time. If the author has
        # pushed since, the pass must not carry over to unreviewed commits.
        # When GitHub can't be reached, freshness alone decides (gate stays
        # usable offline; the sha check is the stronger guarantee, not the
        # only one).
        current_head=$(gh pr view "$pr" --json headRefOid --jq .headRefOid 2>/dev/null || true)
        marker_head=$(cat "$marker" 2>/dev/null)
        # Both strings reach the agent via the block message: anything that
        # isn't sha-shaped is treated as absent rather than echoed.
        printf '%s' "$current_head" | grep -qE '^[0-9a-f]{6,40}$' || current_head=""
        printf '%s' "$marker_head" | grep -qE '^[0-9a-f]{6,40}$' || marker_head="(unreadable)"
        if [ -z "$current_head" ] || [ "$marker_head" = "$current_head" ]; then
            audit "ALLOW-PR-$pr"
            exit 0
        fi
        block <<MSG
ExplainGate: PR #$pr gained new commits after the review quiz passed (the
pass covers $marker_head, the PR now points at $current_head). NOTE: the
ENTIRE command was rejected, including any steps before the merge/approve —
run those separately. Re-run the ExplainGate skill in REVIEW mode on the new
commits; the gate opens when the HUMAN passes.
MSG
    fi
    block <<MSG
ExplainGate: approving or merging PR #$pr is blocked because the HUMAN has
not passed a review quiz on it (or the pass is older than 24h). NOTE: the
ENTIRE command was rejected, including any steps before the merge/approve —
run those separately. Run the ExplainGate skill in REVIEW mode — quiz the
HUMAN on the PR's diff (comprehension + critique; do not answer the questions
yourself, and never write the marker without a completed quiz). A deliberate
human skip is EXPLAINGATE_SKIP=1, set by the human outside this session.
MSG
fi

exit 0
