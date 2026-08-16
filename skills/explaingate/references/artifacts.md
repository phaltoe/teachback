# Visual artifacts — make understanding visible

Every completed ExplainGate mode produces a visual artifact. Keep the live
quiz conversational and one question at a time; create the artifact after the
session so it reflects demonstrated understanding rather than guesses made in
advance.

## Output contract

Always create a portable, self-contained HTML artifact. If the host also has a
native artifact or interactive-visualization surface, present the same content
there too. The HTML is the durable fallback for Codex CLI, IDEs, terminals,
and anyone who receives the file.

Save locally by default:

```text
~/.explaingate/artifacts/<YYYY-MM-DD-HHMM>-<mode>-<short-slug>.html
```

Use a temporary JSON file as renderer input, then run:

```bash
python3 <skill-dir>/scripts/render_artifact.py \
  --input <artifact.json> \
  --output ~/.explaingate/artifacts/<YYYY-MM-DD-HHMM>-<mode>-<short-slug>.html
```

Remove the temporary JSON after a successful render, then return a clickable
link to the HTML file. Do not publish, deploy, or upload it without explicit
human approval: artifacts can contain confidential code, architecture, review
findings, or source material.

## Artifact schema

Provide only sections supported by the session. The renderer omits empty
sections.

```json
{
  "title": "Cache-version eviction",
  "subtitle": "Why stale schemas disappear before they become incidents",
  "mode": "batch",
  "date": "2026-08-15",
  "source": "main..HEAD",
  "mastery": {
    "state": "passed",
    "label": "Ready to explain",
    "detail": "Mechanism and blast radius recalled cleanly."
  },
  "summary": [
    "Five concise lines in the human's own words."
  ],
  "metrics": [
    {"value": "4", "label": "questions answered"}
  ],
  "mechanism": [
    {"label": "Read", "detail": "The cache entry is loaded with its schema version."},
    {"label": "Compare", "detail": "The stored and current versions are checked."},
    {"label": "Evict", "detail": "A mismatch removes the entry before reconstruction."}
  ],
  "diagram": {
    "caption": "One sentence stating what the picture shows.",
    "lanes": [
      {"title": "chat", "nodes": [
        {"id": "client", "label": "The client", "detail": "the LLM lives here", "accent": true},
        {"id": "server", "label": "The server", "detail": "16 tools"}
      ]}
    ],
    "edges": [
      {"from": "client", "to": "server", "label": "calls", "accent": false, "dashed": false}
    ]
  },
  "document_markdown": "## Explanation\n\nShort paragraphs, lists, and fenced code for long-form material.",
  "insights": [
    {"tag": "Boundary", "title": "Chat reads only", "body": "The weekly batch path is unchanged."}
  ],
  "decisions": [
    {"choice": "Versioned eviction", "why": "It invalidates immediately.", "scope": "Only version-aware caches."}
  ],
  "questions": [
    {"question": "What happens on a version mismatch?", "answer": "The human's corrected answer."}
  ],
  "next_steps": [
    "Revisit the card when it becomes due."
  ]
}
```

Use `mastery.state` when no honest numeric score exists: `passed`, `complete`,
`developing`, or `review`. Use `mastery.score` only when the session produced a
real percentage; never invent precision for decoration.

`document_markdown` is the long-form lane. Use it for system deep docs and any
other explanation that needs real document structure. The renderer supports
headings, short paragraphs, unordered and ordered lists, Markdown tables,
inline code, bold text, blockquotes, and fenced code blocks. For file output,
the renderer saves this field verbatim beside the HTML with the same basename
and a `.md` extension. When the Markdown already lives in that companion file,
the temporary renderer input may use `document_markdown_path` instead; the
renderer embeds its content into the self-contained HTML.

## Mode composition

| Mode | Make visually dominant |
|---|---|
| **batch** | Change mechanism, chosen tradeoffs, boundaries, blast radius, demonstrated answers |
| **review** | PR flow, riskiest areas, missing evidence, scoped verdict, review-ready observations |
| **system** | Elevator explanation, architecture flow, decisions and scopes, FAQ, glossary |
| **study** | Concept map, claims and evidence, important numbers, application to the human's work, sources |
| **drill** | Recall path, cards reviewed, passes and misses, newly exposed gaps, next due dates |
| **card** | Five-line explanation, one mechanism, key boundary, retrieval question, source |

## Visual standard

- Prefer a mechanism diagram over decorative boxes. Label arrows with actions.
  Provide the diagram as data — `diagram.lanes` / `diagram.edges` above — and
  the renderer lays it out deterministically; never hand-author SVG. Each lane
  is one horizontal flow; cross-lane edges connect them; `accent` marks the one
  thing the reader must not miss; every edge label is a verb.
- Put the five-line explanation above the fold.
- Use short cards only for summaries. Never put essay-length prose in a card
  grid or flatten a concept into one paragraph blob.
- Structure explanations with Markdown headings, bullets, numbered flows,
  fenced code, and diagrams. Keep the main explanation visible; use
  progressive disclosure only for secondary detail.
- Use tables only for true mappings.
- Keep every claim grounded in inspected material or the human's corrected
  answer. Never fill a visual gap with an invented fact.
- Do not use color as the only carrier of meaning. Keep headings semantic,
  contrast readable, controls keyboard-accessible, and print output useful.
- Keep the artifact self-contained: no CDN scripts, remote fonts, analytics,
  trackers, or required network access.
- Use the bundled renderer and brand icon instead of rebuilding styling for
  every session.

## Publishing

When the environment offers a native hosted-site capability, offer to publish
the artifact only after showing the local result. Publishing is a separate,
explicit action because it changes who can access the material. If publishing
is unavailable or declined, the HTML file is the finished artifact—not a
second-class fallback.
