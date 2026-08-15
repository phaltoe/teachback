#!/bin/bash
# SessionStart nudge: if deck cards are due, tell Claude so it can offer a
# drill. Read-only, fails silent — a broken deck must never break a session.

set -u

deck="$HOME/.explaingate/deck.md"
[ -f "$deck" ] || exit 0

today=$(date +%Y-%m-%d)
due=$(grep -oE 'due: [0-9]{4}-[0-9]{2}-[0-9]{2}' "$deck" 2>/dev/null | awk -v t="$today" '$2 <= t' | wc -l | tr -d ' ')

case "$due" in
    ''|0|*[!0-9]*) exit 0 ;;
esac

echo "ExplainGate: $due card(s) due for spaced-repetition drill. When a natural pause comes, offer the human a five-minute drill (explaingate skill, drill mode) — don't interrupt active work for it."
exit 0
