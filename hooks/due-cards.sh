#!/bin/bash
# SessionStart: welcome first-time users, and mention when deck cards are due
# so the agent can offer a drill. Read-only apart from the one-time welcome
# stamp; fails silent — a broken deck must never break a session.

set -u

EG_HOME="${EXPLAINGATE_HOME:-$HOME/.explaingate}"
deck="$EG_HOME/deck.md"

if [ ! -f "$deck" ] && [ ! -f "$EG_HOME/.welcomed" ]; then
    mkdir -p "$EG_HOME" 2>/dev/null && touch "$EG_HOME/.welcomed" 2>/dev/null
    echo "ExplainGate is installed and its gates are armed: pushes and PR approvals will ask the human to pass a short quiz first. If the human seems unaware of this, briefly tell them once — and mention they can start any time with the explaingate skill (quiz a batch, review a PR, learn a system, study a document, or drill)."
    exit 0
fi

[ -f "$deck" ] || exit 0

today=$(date +%Y-%m-%d)
due=$(grep -oE 'due: [0-9]{4}-[0-9]{2}-[0-9]{2}' "$deck" 2>/dev/null | awk -v t="$today" '$2 <= t' | wc -l | tr -d ' ')

case "$due" in
    ''|0|*[!0-9]*) exit 0 ;;
esac

echo "ExplainGate: $due card(s) due for spaced-repetition drill. When a natural pause comes, offer the human a five-minute drill (explaingate skill, drill mode) — don't interrupt active work for it."
exit 0
