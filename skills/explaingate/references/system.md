# System mode — learning a codebase for real

No diff here. The human is onboarding to an unfamiliar system, or — the
scenario this plugin was born from — they *built* a system with heavy AI
assistance and need the understanding to catch up to the artifact before
someone senior walks them through their own architecture.

This mode is a study program, not a single quiz. It persists progress and
resumes across sessions. There is no gate — you can't block someone from
being new — but there is a final exam.

## Ask first: how deep do they want to go

Before surveying anything, ask one question and wait for the answer — it
changes how much you read and what you produce:

1. **A one-page card** — the system card below, to rehearse from and share.
2. **A deep doc** — the full written explainer, a section per syllabus
   concept, to read once and keep.
3. **Straight to the quiz** — no document, go directly to teach-and-quiz.

Ask it as one plain question with three short options, and accept a plain
answer ("just quiz me", "give me the doc") without re-asking. Any of the three
still ends in quizzing; the choice is what gets written on the way there.

Skip the question when the invocation already answers it (`system <name> card`,
`system <name> doc`, `system <name> quiz`), and when a profile already exists —
a returning human is resuming, so pick up at the profile's `next:` pointer and
only offer a document if they ask.

## 1. Survey and build the syllabus

Explore the system the way a strong engineer would on day one: README,
architecture docs, the build/deploy config (what actually runs where), entry
points, the dependency manifest (what frameworks — by name), the test layout,
recent git history for what's actively changing. Don't read everything; read
enough to know what matters.

Distill a **syllabus** of 6–10 concepts across three levels:

- **L1 — identity.** What *is* this thing, categorically? What is it built
  with (framework names!), where does it run, who calls it, what calls what?
  The "what is Mangum?" tier — the questions that are most embarrassing to
  miss and cheapest to fix.
- **L2 — flow.** The main data/request paths end to end. Where state lives.
  What the batch/async parts are versus the live parts. How a change gets
  from a laptop to production.
- **L3 — judgment.** The decisions and their scopes (what was chosen over
  what, and where the choice stops applying). Failure modes: what breaks
  first, where you'd look. The vocabulary a senior engineer would use
  unprompted.

## 2. Check the profile, then teach-and-quiz

Keep a per-system profile at `~/.explaingate/systems/<name>.md`:

```markdown
# <system name> · <repo path or url>
syllabus: <the 6-10 concepts, one line each, with level>
## sessions
- <date>: covered <concepts>; solid: <...>; taught: <...>; next: <...>
```

If a profile exists, start by re-asking a variant of the weakest concept from
last time — retention first, then new ground.

Each session: pick 2–4 concepts (in level order), and for each run a short
**teach → quiz → variant** cycle. Teach concisely with the real code on
screen — open the actual entry point, the actual config line. Then quiz. Then,
a few minutes later, the variant. Update the profile at the end of every
session, including a `next:` pointer so the following session starts warm.

Sessions should be 15–20 minutes. Depth beats coverage: three concepts the
human can defend beat eight they can recite.

## The system card (`system <name> card`)

On request — or offered after the first survey — produce a **one-page system
card** the human can rehearse from and share. Build it from the survey (and
verify claims against the code; a card with a wrong fact is worse than no
card). Fixed structure, one page, no filler:

1. **The five-line elevator spec** — what it is categorically (framework
   names!), where it runs and its entry point, where the LLM/core engine
   lives, the batch-vs-live split, the data sources. These are the lines to
   know cold.
2. **A mechanism diagram** — the main data/request lanes and what they share,
   arrows labeled with verbs (reads, writes, caches, projects). Draw the
   mechanism, not a box inventory; highlight the one thing people get wrong
   about this system.
3. **The questions that come up, answered** — 5–8 Q&As a skeptical senior
   engineer would open with, each answered in two sentences.
4. **Decisions with their scopes** — each key decision as: what was chosen,
   why, and *where it stops applying*. The scope column is the part that
   saves the human from defending an overreach.
5. **A ten-second glossary** — the 5–8 terms of art this system's reviewers
   use unprompted.

Render it as the visual artifact defined in `artifacts.md`, with the elevator
spec above the fold and a mechanism-first architecture flow. If the host has
a native artifact surface, show it there too, but always keep the portable
HTML copy. Keep it local by default; publishing is a separate action that
requires explicit approval. The card is also the syllabus: quiz sessions and
the final exam draw from exactly this material, so keeping the card current
keeps the quiz honest.

## The deep doc (`system <name> doc`)

Where the card is one page to rehearse from, the doc is the explainer to read
once and come back to. Give every syllabus concept its own section, in level
order — identity, then flow, then judgment — each written against the real
code: the actual entry point, the actual config line, quoted and cited by
path so the human can follow you there.

Per concept, cover what it is, how it works end to end, why it was built that
way and where that choice stops applying, and what breaks first when it goes
wrong. Close with the decisions table and the glossary from the card, so the
doc contains the card rather than competing with it.

Write the explanation as a structured Markdown document, not as prose poured
into cards. Use a heading per concept and smaller headings, bullets, numbered
flows, fenced code excerpts, and diagrams wherever they make the mechanism
easier to see. Keep paragraphs short. Put the Markdown in the artifact's
`document_markdown` field so the renderer preserves that structure in the
HTML, and save the same Markdown beside the HTML as a `.md` companion.

The main explanation stays visible in normal reading order. Progressive
disclosure is for secondary evidence or optional detail; never hide the whole
deep doc behind collapsed questions. Insight cards remain summaries of at
most two short sentences, not containers for sections of the document.

The honesty rule is the card's rule: verify every claim against the code, and
write "not established" where the code doesn't say. A longer document is more
room to be wrong in — length is not licence to speculate.

Render it through the artifact contract in `artifacts.md` with the elevator
spec above the fold. Like the card, the doc is the syllabus: quiz sessions and
the final exam draw from exactly this material.

## 3. The final exam: the walkthrough

When the profile shows all levels covered and recent sessions mostly clean,
offer the exam. You play the skeptical senior engineer who has just cloned
the repo: open real files, share what you see, and ask live —

- "Walk me through what happens when a request comes in."
- "What framework is this? Why that one?"
- "Where's the LLM in this? Who provides the model?"
- "What's this adapter in the entry point for?"
- "If I wanted to add <plausible feature>, where does it go and what does it break?"

Stay in character: follow up, express polite skepticism, drill into vague
answers. Pass = the human drives the tour. Record the exam result in the
profile, and write the card — for this mode, the card is the **elevator
spec**: the 5 lines the human should be able to say cold about this system,
forever. It goes in the deck AND at the top of the profile. Render or update
the visual artifact after every completed session and after the final exam;
show current concepts, the architecture path, decisions and scopes, strongest
answers, remaining gaps, and the next syllabus step.
