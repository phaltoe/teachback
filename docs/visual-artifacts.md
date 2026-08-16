# Visual artifacts

Every completed ExplainGate session becomes a polished visual explanation you
can reopen, rehearse from, print, or share deliberately. The live quiz stays
conversational; the artifact is the durable view of what you demonstrated,
what was corrected, and what comes next.

[Documentation](README.md) · [Getting started](getting-started.md) · [Workflows](workflows.md) · [Gates and data](gates-and-data.md) · [Troubleshooting](troubleshooting.md)

## What gets created

ExplainGate always writes a self-contained HTML file:

```text
~/.explaingate/artifacts/<YYYY-MM-DD-HHMM>-<mode>-<short-name>.html
```

It contains its styling and ExplainGate icon, needs no internet connection,
and opens in any modern browser. No remote fonts, scripts, analytics, or
trackers are loaded.

A system deep explainer also writes the structured Markdown source beside the
HTML:

```text
~/.explaingate/artifacts/<YYYY-MM-DD-HHMM>-system-<short-name>.md
```

The visible explanation uses normal document structure—headings, short
paragraphs, lists, tables, diagrams, and fenced code—while cards stay compact
and summarize only the ideas worth rehearsing.

When the client offers a native artifact or visualization surface,
ExplainGate can present the same material there as well. The HTML copy is
still created so the result remains portable across Claude Code, Codex,
terminals, IDEs, and other tools.

## What each mode emphasizes

| Mode | Visual story |
|---|---|
| **Batch** | How the change works, its tradeoffs and boundaries, blast radius, and the answers you demonstrated |
| **Review** | The PR's behavior flow, riskiest areas, missing evidence, scoped verdict, and review-ready observations |
| **System** | Elevator explanation, architecture path, decisions and scopes, likely questions, and glossary |
| **Study** | Concept map, claims and evidence, important numbers, applications, corrected answers, and sources |
| **Drill** | Retrieval path, recalls and misses, gaps uncovered, corrected answers, and next due dates |

Artifacts are not generic dashboards. Sections with no useful content are
omitted, and the mechanism or concept relationship stays visually dominant.
The five-line explanation appears near the top so the page is useful at a
glance.

## Passed, developing, and review states

A visual artifact is a learning record, not automatically a certificate.

- A passed session shows that the required understanding was demonstrated.
- An incomplete batch uses a **developing** state and makes the remaining gaps
  visible; the push gate stays closed.
- An incomplete PR review uses a **review** state and does not create the
  approval marker.
- A numeric score appears only when the session produced a real percentage.

This lets every genuine session end with something useful without disguising
an unfinished quiz as mastery.

## Generate or refresh one directly

Ask in plain language, or use:

| Client | Command |
|---|---|
| Claude Code | `/explaingate artifact` |
| Codex | `$explaingate artifact` |

This rebuilds the visual for the current or most recent scope without running
a quiz or writing a pass marker. Bare `card` refreshes both the current batch's
compact deck card and its visual artifact.

## Opening, printing, and sharing

ExplainGate returns a clickable local-file link after rendering. You can also
open the file from `~/.explaingate/artifacts/` in a browser. The layout adapts
to phone-sized screens and includes a print-friendly style for saving as PDF.

Artifacts are private local files by default. They may contain confidential
code, architecture details, review findings, or excerpts from study material.
Inspect and redact the page before sharing it.

Publishing or uploading is never automatic. If a host offers a site-publishing
feature, ExplainGate may offer it only after showing the local artifact and
must receive explicit approval before changing who can access the content.

For platform context, see OpenAI's documentation for
[interactive visualizations](https://learn.chatgpt.com/docs/visualizations)
and [hosted sites](https://learn.chatgpt.com/docs/sites). Native rendering and
publishing availability varies by client; portable HTML is ExplainGate's
consistent cross-client format.

## If an artifact is missing

Check the local directory:

```bash
ls ~/.explaingate/artifacts
```

Then ask ExplainGate to regenerate it with `artifact`. If the renderer reports
a missing bundled icon or script, reinstall the current plugin version and
start a new Claude Code session or Codex thread. Continue with
[Troubleshooting](troubleshooting.md) for installation and refresh issues.
