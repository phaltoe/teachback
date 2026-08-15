# Drill mode — retention

A pass today is not knowledge next month. Drill mode resurfaces old cards as
fresh variant questions, because retrieving a fading memory is what makes it
stay — re-reading doesn't, re-answering does.

## Selecting cards

Read `~/.explaingate/deck.md` (and any system profiles in
`~/.explaingate/systems/`). Prioritize, in order:

1. Cards whose `score:` line lists `taught:` concepts — the human missed
   these once; they fade fastest.
2. Old cards: roughly, anything not touched in 3+ weeks. (No need for a
   formal spaced-repetition algorithm — "missed once" and "stale" cover most
   of the value at none of the machinery.)
3. Cards for systems/repos the human is *currently* working in — relevance
   makes retrieval stick.

Pick 3–5. A drill should take five minutes; it's a habit, not an event.

## Asking

Never re-ask a card's original question verbatim — the human may remember the
*answer's shape* without the understanding. Ask variants: rotate the angle
(mechanism → blast radius), invert it ("what would make this stop being
true?"), or apply it ("you're adding feature X — does this decision
constrain you?"). For scoped decisions, the variant is always available:
"where does that stop applying?"

Same shared mechanics: one at a time, honest grading, teach-then-variant on
misses.

## Recording

Update each drilled card's `score:` line in place — a clean recall clears an
old `taught:` mark; a miss adds one. Append today's date to the card header
so staleness stays computable. If a card is recalled cleanly twice in a row
across drills, tell the human it's retired (stop drilling it) — mastery is
allowed to be finished.
