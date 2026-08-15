#!/usr/bin/env python3
"""Render an ExplainGate session artifact (JSON, schema in
references/artifacts.md) into a self-contained HTML page.

Stdlib only, no network, output works in light and dark, prints fine.
Empty or missing sections are omitted rather than rendered hollow.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

CSS = """
:root {
  --bg: #f6f5f2; --surface: #ffffff; --ink: #22201b; --muted: #6c675d;
  --accent: #b45309; --accent-soft: #f6e8d7; --line: #e3dfd6; --code: #efece5;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #1a1813; --surface: #221f19; --ink: #e9e6de; --muted: #a19c90;
    --accent: #e5a158; --accent-soft: #33291c; --line: #363228; --code: #2b2820;
  }
}
* { box-sizing: border-box; }
body { background: var(--bg); color: var(--ink); margin: 0;
  font: 15px/1.55 -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
  padding: 2.5rem 1.25rem 4rem; }
main { max-width: 46rem; margin: 0 auto; }
h1 { font-size: 1.65rem; letter-spacing: -0.02em; margin: 0 0 0.2rem; }
.sub { color: var(--muted); margin: 0 0 0.4rem; }
.meta { color: var(--muted); font-size: 0.85rem; margin-bottom: 1.5rem; }
h2 { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.09em;
  color: var(--accent); margin: 2rem 0 0.6rem; }
.pill { display: inline-block; background: var(--accent-soft); color: var(--accent);
  border-radius: 999px; padding: 0.15rem 0.7rem; font-size: 0.82rem; font-weight: 600; }
.summary { background: var(--surface); border: 1px solid var(--line);
  border-left: 4px solid var(--accent); border-radius: 8px; padding: 1rem 1.25rem; }
.summary p { margin: 0.3rem 0; }
.metrics { display: flex; flex-wrap: wrap; gap: 0.75rem; margin: 0.75rem 0; }
.metric { background: var(--surface); border: 1px solid var(--line); border-radius: 8px;
  padding: 0.6rem 1rem; min-width: 7rem; }
.metric b { display: block; font-size: 1.3rem; font-variant-numeric: tabular-nums; }
.metric span { color: var(--muted); font-size: 0.82rem; }
ol.mech { margin: 0.5rem 0; padding-left: 1.4rem; }
ol.mech li { margin: 0.45rem 0; }
ol.mech b { color: var(--accent); }
.cards { display: grid; gap: 0.75rem; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 8px;
  padding: 0.8rem 1rem; }
.card .tag { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em;
  color: var(--accent); }
.card h3 { margin: 0.15rem 0 0.3rem; font-size: 1rem; }
.card p { margin: 0; color: var(--muted); }
table { border-collapse: collapse; width: 100%; margin: 0.5rem 0; }
th, td { text-align: left; padding: 0.45rem 0.6rem; border-bottom: 1px solid var(--line);
  vertical-align: top; }
th { color: var(--muted); font-weight: 600; font-size: 0.82rem; }
.scope { color: var(--muted); font-size: 0.92em; }
dl.qa dt { font-weight: 600; margin-top: 0.7rem; }
dl.qa dd { margin: 0.15rem 0 0; color: var(--muted); }
ul.next { margin: 0.5rem 0; padding-left: 1.3rem; }
.wrap { overflow-x: auto; }
@media print { body { padding: 0.5rem; } .pill { border: 1px solid var(--accent); } }
"""


def esc(value: object) -> str:
    return html.escape(str(value)) if value is not None else ""


def section(title: str, body: str) -> str:
    return f"<h2>{esc(title)}</h2>\n{body}" if body else ""


def render(data: dict) -> str:
    parts: list[str] = []

    mastery = data.get("mastery") or {}
    badge = mastery.get("label") or mastery.get("state") or ""
    if mastery.get("score") is not None:
        badge = f"{badge} · {mastery['score']}%" if badge else f"{mastery['score']}%"
    meta_bits = [data.get("mode"), data.get("date"), data.get("source")]
    meta = " · ".join(esc(b) for b in meta_bits if b)

    parts.append(f"<h1>{esc(data.get('title', 'ExplainGate session'))}</h1>")
    if data.get("subtitle"):
        parts.append(f"<p class='sub'>{esc(data['subtitle'])}</p>")
    header_line = []
    if badge:
        detail = esc(mastery.get("detail", ""))
        header_line.append(f"<span class='pill' title='{detail}'>{esc(badge)}</span>")
    if meta:
        header_line.append(f"<span class='meta'>{meta}</span>")
    if header_line:
        parts.append("<p class='meta'>" + " &nbsp; ".join(header_line) + "</p>")

    if data.get("summary"):
        lines = "".join(f"<p>{esc(line)}</p>" for line in data["summary"])
        parts.append(f"<div class='summary'>{lines}</div>")

    if data.get("metrics"):
        cells = "".join(
            f"<div class='metric'><b>{esc(m.get('value'))}</b><span>{esc(m.get('label'))}</span></div>"
            for m in data["metrics"]
        )
        parts.append(f"<div class='metrics'>{cells}</div>")

    if data.get("mechanism"):
        steps = "".join(
            f"<li><b>{esc(s.get('label'))}</b> — {esc(s.get('detail'))}</li>"
            for s in data["mechanism"]
        )
        parts.append(section("Mechanism", f"<ol class='mech'>{steps}</ol>"))

    if data.get("insights"):
        cards = "".join(
            "<div class='card'>"
            + (f"<div class='tag'>{esc(i.get('tag'))}</div>" if i.get("tag") else "")
            + f"<h3>{esc(i.get('title'))}</h3><p>{esc(i.get('body'))}</p></div>"
            for i in data["insights"]
        )
        parts.append(section("Insights", f"<div class='cards'>{cards}</div>"))

    if data.get("decisions"):
        rows = "".join(
            f"<tr><td>{esc(d.get('choice'))}</td><td>{esc(d.get('why'))}</td>"
            f"<td class='scope'>{esc(d.get('scope'))}</td></tr>"
            for d in data["decisions"]
        )
        table = (
            "<div class='wrap'><table><tr><th>Decision</th><th>Why</th>"
            f"<th>Where it stops applying</th></tr>{rows}</table></div>"
        )
        parts.append(section("Decisions — with their scopes", table))

    if data.get("questions"):
        qa = "".join(
            f"<dt>{esc(q.get('question'))}</dt><dd>{esc(q.get('answer'))}</dd>"
            for q in data["questions"]
        )
        parts.append(section("Questions and answers", f"<dl class='qa'>{qa}</dl>"))

    if data.get("next_steps"):
        items = "".join(f"<li>{esc(s)}</li>" for s in data["next_steps"])
        parts.append(section("Next", f"<ul class='next'>{items}</ul>"))

    body = "\n".join(p for p in parts if p)
    title = esc(data.get("title", "ExplainGate session"))
    return (
        "<!doctype html>\n<html lang='en'>\n<head>\n<meta charset='utf-8'>\n"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>\n"
        f"<title>{title}</title>\n<style>{CSS}</style>\n</head>\n"
        f"<body><main>\n{body}\n</main></body>\n</html>\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="artifact JSON path")
    parser.add_argument("--output", required=True, help="HTML output path")
    args = parser.parse_args()

    try:
        data = json.loads(Path(args.input).read_text())
    except (OSError, json.JSONDecodeError) as exc:
        print(f"render_artifact: cannot read input: {exc}", file=sys.stderr)
        return 1

    out = Path(args.output).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(data))
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
