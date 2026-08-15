# Study mode — absorbing a document, page, or topic

The human hands you material — a design doc, an RFC, a vendor PDF, a webpage,
a pasted excerpt, or just a topic name — and wants to *absorb* it, not skim
it. Reading feels like learning but isn't; this mode converts reading into
retrieval by quizzing on the material and carding it into the
spaced-repetition deck, so the content comes back before it fades.

## Ingest

Accept any of:

- a **local file path** — read it directly (markdown, code, PDF, whatever the
  environment can read);
- a **URL** — fetch the page;
- **pasted text** — use as-is;
- a bare **topic** (`card <topic>` or `study <topic>` with no source) —
  research it in the current repo/docs first, and say what you drew from.

If the material is long, don't pretend to cover it in one sitting: split it
into sections, cover 2–3 per session, and keep a profile at
`~/.explaingate/studies/<slug>.md` (same shape as system profiles: what's
covered, what was taught, what's next) so sessions resume where they left off.

## Distill, then quiz

Pull out the 4–8 things worth *owning* from the material — not a summary of
everything, but what the human would need under questioning:

- the **claims** that matter (and the evidence the doc gives);
- the **mechanisms** it describes (how the thing works, not that it exists);
- the **numbers** with consequences (limits, costs, thresholds);
- the **scope** — what the doc explicitly does not cover or promise;
- the **application**: how this lands on the human's own systems and
  decisions. This is where absorption actually happens — always include at
  least one question of the form "given what this doc says, what changes
  about <their actual work>?"

Then the standard cycle per concept: quiz first (they did just read it),
teach on misses, re-ask a variant later in the session. Same shared
mechanics: one question at a time, honest grading, their words not yours.

## Card it

Every concept that survives the session becomes a deck card (format in
SKILL.md), with a `src:` line pointing at the file path or URL so a future
drill or descent can reopen the source. Answer material on the card must be
self-contained enough to grade a recall *without* re-fetching the source —
the source link is for going deeper, not for grading.

Cards start at box 1, due tomorrow, like everywhere else. From there the
drill schedule owns them: the doc read once, then retrieved at 1, 3, 7, 21,
45 days, is the difference between "I read that RFC" and knowing it.

After the session, render the visual artifact defined in `artifacts.md`.
Organize it around the concept map or mechanism, claims and evidence,
consequential numbers, explicit scope limits, application to the human's
work, corrected answers, and source. For a long source, show covered material
and the next section rather than implying the whole document was mastered.
