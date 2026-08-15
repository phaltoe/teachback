# Drill mode — spaced repetition and concept descent

A pass today is not knowledge next month. Drill mode brings cards back on a
real spaced-repetition schedule — retrieving a fading memory is what makes it
stay; re-reading doesn't, re-answering does. It also supports a focused
descent on a single concept when the human wants depth, not breadth.

## The schedule (Leitner boxes)

Every card carries `box: <1-5>` and `due: <date>` (format in SKILL.md).
Intervals per box:

| box | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| next review in | 1 day | 3 days | 7 days | 21 days | 45 days |

- **Clean recall** → box + 1 (cap at 5), `due` = today + the *new* box's
  interval, append `<date>:pass` to `history`.
- **Miss** → box = 1, `due` = tomorrow, append `<date>:miss` and note the
  missed concept. No shame attached: the reset *is* the algorithm — a miss
  means the interval outran the memory, so the schedule tightens.
- **Retirement**: after the second clean pass at box 5, replace the state
  line with `retired: <date>` and tell the human — mastery is allowed to be
  finished. A retired card can be revived (at box 3) if its subject changes.

New cards from any mode start at `box: 1 · due: tomorrow`. Cards that were
`taught:` during their creating quiz also start at box 1 — being taught is
encoding, not yet retrieval.

## A standard drill (`drill`)

Read `~/.explaingate/deck.md`. Select **due cards only** (`due` ≤ today),
prioritized: (1) cards whose history ends in a miss, (2) lowest box first,
(3) cards for the repo/system the human is currently working in — relevance
makes retrieval stick. Take 3–5; a drill is five minutes, a habit, not an
event. If nothing is due, say so and stop — drilling ahead of schedule
weakens the spacing effect; don't do it "while we're here".

**Never re-ask a card's `Q:` verbatim** — the human may remember the answer's
shape without the understanding. Ask variants: rotate the angle (mechanism →
blast radius), invert it ("what would make this stop being true?"), or apply
it ("you're adding feature X — does this decision constrain you?"). For
scoped decisions the variant is always available: "where does that stop
applying?"

Same shared mechanics as everywhere: one question at a time, honest grading,
teach-then-variant on misses. Update each drilled card's state line in place.

## A concept descent (`drill <concept>`)

When the human names a concept ("drill me on the cache eviction", "go deep on
the grader"), switch from breadth to depth. Gather the matching cards *and*
the primary material (the actual code, the system profile) — a descent often
outgrows what the cards contain.

Descend one rung at a time, each rung one question, each building on the
last answer:

1. **Recall** — what is it, in their words.
2. **Mechanism** — how it actually works; what calls what.
3. **Edges** — where it breaks, what input defeats it, what's deliberately
   out of scope.
4. **Application** — a concrete hypothetical: "you need to change X — what
   does this concept force on you?"
5. **Connection** — how it relates to a *different* concept in the deck or
   system ("how does this interact with the retry logic?").

Stop when the human clears two rungs past their previous depth, or when a
rung exposes a gap — then teach the gap, and card it: update the existing
card (append the missed concept, reset its box) or mint a new card for the
newly-uncovered sub-concept. A descent that finds no gap by rung 5 is a
strong signal — say so, and consider fast-tracking the card up a box.

## Recording

All state lives on the card's state line (`box`, `due`, `history`) — update
it in place; never append duplicate cards for the same concept. If a drill
reveals two cards covering the same concept, merge them and say so.

Render the visual artifact defined in `artifacts.md` after every completed
standard drill or concept descent. Show the retrieval path, cards reviewed,
clean recalls and misses, newly exposed gaps, corrected answers, and next due
dates. Use honest counts only; if nothing is due and no drill occurs, say so
and do not manufacture an artifact that implies a completed session.

## Deck hygiene

At the start of a drill, glance at the deck's health: if retired cards are
piling up, move them to `~/.explaingate/deck-archive.md` so the working deck
stays scannable; if two cards front the same concept under different titles,
merge them and say so. The deck is a working set, not a journal — the archive
keeps history without slowing every future drill. (The audit log rotates
itself; the deck is curated by you, deliberately.)
