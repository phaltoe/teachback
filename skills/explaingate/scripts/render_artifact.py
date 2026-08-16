#!/usr/bin/env python3

import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse


def escaped(value):
    return html.escape(str("" if value is None else value), quote=True)


def as_list(payload, key):
    value = payload.get(key, [])
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"{key} must be a list")
    return value


def render_summary(items):
    if not items:
        return ""
    lines = "".join(f"<li>{escaped(item)}</li>" for item in items)
    return f'<ul class="hero-summary">{lines}</ul>'


def render_metrics(items):
    if not items:
        return ""
    cards = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("metrics entries must be objects")
        cards.append(
            '<div class="metric">'
            f'<strong>{escaped(item.get("value"))}</strong>'
            f'<span>{escaped(item.get("label"))}</span>'
            "</div>"
        )
    return f'<section class="metrics" aria-label="Session highlights">{"".join(cards)}</section>'


def render_mechanism(items):
    if not items:
        return ""
    steps = []
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValueError("mechanism entries must be objects")
        steps.append(
            '<article class="flow-step">'
            f'<span class="step-number">{index:02d}</span>'
            f'<h3>{escaped(item.get("label"))}</h3>'
            f'<p>{escaped(item.get("detail"))}</p>'
            "</article>"
        )
    return (
        '<section class="section mechanism">'
        '<div class="section-heading"><span>Mechanism</span><h2>How it works</h2></div>'
        f'<div class="flow">{"".join(steps)}</div>'
        "</section>"
    )



def render_diagram(diagram):
    if not diagram:
        return ""
    if not isinstance(diagram, dict):
        raise ValueError("diagram must be an object")
    lanes = diagram.get("lanes") or []
    edges = diagram.get("edges") or []
    if not isinstance(lanes, list) or not lanes:
        raise ValueError("diagram.lanes must be a non-empty list")

    node_h, lane_gap, arrow_span, margin, title_h = 64, 96, 100, 24, 22
    placed = {}
    lane_rows = []
    for row, lane in enumerate(lanes):
        if not isinstance(lane, dict):
            raise ValueError("diagram lanes must be objects")
        y = margin + title_h + row * (node_h + lane_gap)
        x = margin
        row_nodes = []
        for node in lane.get("nodes") or []:
            label = str(node.get("label", ""))
            detail = str(node.get("detail", ""))
            node_id = node.get("id") or label
            if node_id in placed:
                raise ValueError(f"duplicate diagram node id: {node_id}")
            width = max(130, min(280, int(max(len(label) * 7.6, len(detail) * 6.4)) + 36))
            placed[node_id] = {
                "x": x, "y": y, "w": width, "h": node_h,
                "label": label, "detail": detail,
                "accent": bool(node.get("accent")),
            }
            row_nodes.append(node_id)
            x += width + arrow_span
        lane_rows.append({"title": str(lane.get("title", "")), "y": y, "end_x": x})

    view_w = max(r["end_x"] for r in lane_rows) - arrow_span + margin
    view_h = margin + title_h + len(lanes) * (node_h + lane_gap) - lane_gap + margin

    parts = [
        '<defs><marker id="eg-arr" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>'
    ]
    for lane in lane_rows:
        if lane["title"]:
            parts.append(
                f'<text x="{margin}" y="{lane["y"] - 8}" class="diagram-lane">{escaped(lane["title"])}</text>'
            )
    for box in placed.values():
        stroke = "var(--amber)" if box["accent"] else "currentColor"
        stroke_w = "2" if box["accent"] else "1.3"
        parts.append(
            f'<rect x="{box["x"]}" y="{box["y"]}" width="{box["w"]}" height="{box["h"]}" '
            f'rx="10" fill="none" stroke="{stroke}" stroke-width="{stroke_w}"/>'
        )
        cx = box["x"] + box["w"] // 2
        label_fill = "var(--amber)" if box["accent"] else "currentColor"
        if box["detail"]:
            parts.append(
                f'<text x="{cx}" y="{box["y"] + 28}" text-anchor="middle" class="diagram-label" '
                f'fill="{label_fill}">{escaped(box["label"])}</text>'
            )
            parts.append(
                f'<text x="{cx}" y="{box["y"] + 46}" text-anchor="middle" class="diagram-detail">'
                f'{escaped(box["detail"])}</text>'
            )
        else:
            parts.append(
                f'<text x="{cx}" y="{box["y"] + 37}" text-anchor="middle" class="diagram-label" '
                f'fill="{label_fill}">{escaped(box["label"])}</text>'
            )

    for edge in edges:
        if not isinstance(edge, dict):
            raise ValueError("diagram edges must be objects")
        try:
            src, dst = placed[edge["from"]], placed[edge["to"]]
        except KeyError as missing:
            raise ValueError(f"diagram edge references unknown node: {missing}") from None
        stroke = "var(--amber)" if edge.get("accent") else "currentColor"
        dash = ' stroke-dasharray="5 4"' if edge.get("dashed") else ""
        same_row = src["y"] == dst["y"]
        if same_row and dst["x"] > src["x"]:
            x1, y1 = src["x"] + src["w"], src["y"] + node_h // 2
            x2, y2 = dst["x"], dst["y"] + node_h // 2
            lx, ly, anchor = (x1 + x2) // 2, y1 - 10, "middle"
        else:
            top, bottom = (src, dst) if src["y"] < dst["y"] else (dst, src)
            x1, y1 = src["x"] + src["w"] // 2, src["y"] + (node_h if src is top else 0)
            x2, y2 = dst["x"] + dst["w"] // 2, dst["y"] + (node_h if dst is top else 0)
            lx, ly, anchor = (x1 + x2) // 2 + 8, (y1 + y2) // 2, "start"
        parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
            f'stroke-width="1.3" marker-end="url(#eg-arr)"{dash}/>'
        )
        if edge.get("label"):
            parts.append(
                f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" class="diagram-edge">'
                f'{escaped(edge["label"])}</text>'
            )

    caption = str(diagram.get("caption", ""))
    caption_html = f"<figcaption>{escaped(caption)}</figcaption>" if caption else ""
    aria = escaped(caption or "mechanism diagram")
    return (
        '<section class="section diagram">'
        '<div class="section-heading"><span>Structure</span><h2>The shape of it</h2></div>'
        f'<figure class="diagram-figure"><svg viewBox="0 0 {view_w} {view_h}" role="img" '
        f'aria-label="{aria}">{"".join(parts)}</svg>{caption_html}</figure>'
        "</section>"
    )


def render_insights(items):
    if not items:
        return ""
    cards = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("insights entries must be objects")
        tag = item.get("tag")
        tag_html = f'<span class="tag">{escaped(tag)}</span>' if tag else ""
        cards.append(
            '<article class="insight-card">'
            f"{tag_html}"
            f'<h3>{escaped(item.get("title"))}</h3>'
            f'<p>{escaped(item.get("body"))}</p>'
            "</article>"
        )
    return (
        '<section class="section">'
        '<div class="section-heading"><span>Understanding</span><h2>Ideas worth keeping</h2></div>'
        f'<div class="insight-grid">{"".join(cards)}</div>'
        "</section>"
    )


def render_decisions(items):
    if not items:
        return ""
    rows = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("decisions entries must be objects")
        rows.append(
            "<tr>"
            f'<th scope="row">{escaped(item.get("choice"))}</th>'
            f'<td>{escaped(item.get("why"))}</td>'
            f'<td>{escaped(item.get("scope"))}</td>'
            "</tr>"
        )
    return (
        '<section class="section">'
        '<div class="section-heading"><span>Judgment</span><h2>Decisions and boundaries</h2></div>'
        '<div class="table-wrap"><table><thead><tr><th>Decision</th><th>Why</th><th>Where it stops</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
        "</section>"
    )


def render_questions(items):
    if not items:
        return ""
    rows = []
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValueError("questions entries must be objects")
        rows.append(
            "<details>"
            f'<summary><span>{index:02d}</span>{escaped(item.get("question"))}</summary>'
            f'<p>{escaped(item.get("answer"))}</p>'
            "</details>"
        )
    return (
        '<section class="section">'
        '<div class="section-heading"><span>Retrieval</span><h2>Questions to defend</h2></div>'
        f'<div class="questions">{"".join(rows)}</div>'
        "</section>"
    )


def render_next_steps(items):
    if not items:
        return ""
    rows = "".join(f"<li>{escaped(item)}</li>" for item in items)
    return (
        '<section class="next-steps">'
        '<div><span>Continue</span><h2>What happens next</h2></div>'
        f"<ol>{rows}</ol>"
        "</section>"
    )


def render_inline_markdown(value):
    text = escaped(value)
    text = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*\n]+)\*\*", r"<strong>\1</strong>", text)
    return text


def _is_markdown_block(line):
    stripped = line.lstrip()
    return (
        not stripped
        or stripped.startswith("```")
        or stripped.startswith("#")
        or stripped.startswith("- ")
        or stripped.startswith("> ")
        or stripped.startswith("|")
        or re.match(r"\d+\.\s", stripped) is not None
    )


def render_document_markdown(value):
    markdown = str(value or "").strip()
    if not markdown:
        return ""

    lines = markdown.splitlines()
    blocks = []
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            index += 1
            continue

        if stripped.startswith("```"):
            language = stripped[3:].strip()
            index += 1
            code_lines = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code_lines.append(lines[index])
                index += 1
            if index < len(lines):
                index += 1
            language_class = f' class="language-{escaped(language)}"' if language else ""
            blocks.append(f"<pre><code{language_class}>{escaped(chr(10).join(code_lines))}</code></pre>")
            continue

        heading = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if heading:
            source_level = len(heading.group(1))
            html_level = min(source_level + 1, 5)
            blocks.append(f"<h{html_level}>{render_inline_markdown(heading.group(2))}</h{html_level}>")
            index += 1
            continue

        if stripped.startswith("- "):
            items = []
            while index < len(lines) and lines[index].strip().startswith("- "):
                item_lines = [lines[index].strip()[2:]]
                index += 1
                while index < len(lines) and lines[index].strip() and not _is_markdown_block(lines[index]):
                    item_lines.append(lines[index].strip())
                    index += 1
                items.append(f"<li>{render_inline_markdown(' '.join(item_lines))}</li>")
            blocks.append(f'<ul>{"".join(items)}</ul>')
            continue

        if re.match(r"\d+\.\s", stripped):
            items = []
            start = int(stripped.partition(".")[0])
            while index < len(lines):
                match = re.match(r"\d+\.\s+(.+)$", lines[index].strip())
                if match is None:
                    break
                item_lines = [match.group(1)]
                index += 1
                while index < len(lines) and lines[index].strip() and not _is_markdown_block(lines[index]):
                    item_lines.append(lines[index].strip())
                    index += 1
                items.append(f"<li>{render_inline_markdown(' '.join(item_lines))}</li>")
            start_attr = f' start="{start}"' if start != 1 else ""
            blocks.append(f'<ol{start_attr}>{"".join(items)}</ol>')
            continue

        if stripped.startswith("|") and index + 1 < len(lines):
            separator = lines[index + 1].strip()
            if re.fullmatch(r"\|?(?:\s*:?-{3,}:?\s*\|)+\s*", separator):
                headers = [cell.strip() for cell in stripped.strip("|").split("|")]
                index += 2
                rows = []
                while index < len(lines) and lines[index].strip().startswith("|"):
                    rows.append([cell.strip() for cell in lines[index].strip().strip("|").split("|")])
                    index += 1
                head = "".join(f"<th>{render_inline_markdown(cell)}</th>" for cell in headers)
                body = "".join(
                    f'<tr>{"".join(f"<td>{render_inline_markdown(cell)}</td>" for cell in row)}</tr>'
                    for row in rows
                )
                blocks.append(
                    '<div class="table-wrap markdown-table"><table>'
                    f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
                )
                continue

        if stripped.startswith("> "):
            quote_lines = []
            while index < len(lines) and lines[index].strip().startswith("> "):
                quote_lines.append(lines[index].strip()[2:])
                index += 1
            blocks.append(f"<blockquote>{render_inline_markdown(' '.join(quote_lines))}</blockquote>")
            continue

        paragraph = [stripped]
        index += 1
        while index < len(lines) and not _is_markdown_block(lines[index]):
            paragraph.append(lines[index].strip())
            index += 1
        blocks.append(f"<p>{render_inline_markdown(' '.join(paragraph))}</p>")

    return (
        '<section class="section document">'
        '<div class="section-heading"><span>Deep dive</span><h2>Deep explanations</h2></div>'
        f'<div class="document-body">{"".join(blocks)}</div>'
        "</section>"
    )


def load_document_markdown(payload):
    inline = payload.get("document_markdown")
    source_path = payload.get("document_markdown_path")
    if inline and source_path:
        raise ValueError("provide document_markdown or document_markdown_path, not both")
    if source_path:
        return Path(str(source_path)).read_text()
    return inline


def render_source(source):
    safe_source = escaped(source)
    parsed = urlparse(str(source or ""))
    if parsed.scheme in {"http", "https"}:
        return f'<a href="{safe_source}" rel="noreferrer">{safe_source}</a>'
    return f"<code>{safe_source}</code>" if safe_source else "Local ExplainGate session"


def load_icon():
    icon = Path(__file__).resolve().parents[1] / "assets" / "explaingate-icon.png"
    if not icon.is_file():
        raise FileNotFoundError(f"missing artifact icon: {icon}")
    encoded = base64.b64encode(icon.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def render(payload):
    if not isinstance(payload, dict):
        raise ValueError("artifact input must be a JSON object")
    title = str(payload.get("title", "")).strip()
    mode = str(payload.get("mode", "")).strip()
    if not title or not mode:
        raise ValueError("title and mode are required")

    mastery = payload.get("mastery") or {}
    if not isinstance(mastery, dict):
        raise ValueError("mastery must be an object")
    raw_score = mastery.get("score")
    if raw_score is None:
        state = str(mastery.get("state", "developing")).lower()
        ring_fill = {"passed": 100, "complete": 100, "developing": 64, "review": 36}.get(state, 64)
        score_text = "✓" if ring_fill == 100 else "↗"
    else:
        try:
            ring_fill = max(0, min(100, round(float(raw_score))))
        except (TypeError, ValueError) as error:
            raise ValueError("mastery.score must be a number from 0 to 100") from error
        score_text = f"{ring_fill}%"

    replacements = {
        "@@TITLE@@": escaped(title),
        "@@SUBTITLE@@": escaped(payload.get("subtitle", "A visual record of understanding")),
        "@@MODE@@": escaped(mode.upper()),
        "@@DATE@@": escaped(payload.get("date", "")),
        "@@SOURCE@@": render_source(payload.get("source", "")),
        "@@ICON@@": load_icon(),
        "@@SUMMARY@@": render_summary(as_list(payload, "summary")),
        "@@METRICS@@": render_metrics(as_list(payload, "metrics")),
        "@@MECHANISM@@": render_mechanism(as_list(payload, "mechanism")),
        "@@DIAGRAM@@": render_diagram(payload.get("diagram")),
        "@@DOCUMENT@@": render_document_markdown(load_document_markdown(payload)),
        "@@INSIGHTS@@": render_insights(as_list(payload, "insights")),
        "@@DECISIONS@@": render_decisions(as_list(payload, "decisions")),
        "@@QUESTIONS@@": render_questions(as_list(payload, "questions")),
        "@@NEXT_STEPS@@": render_next_steps(as_list(payload, "next_steps")),
        "@@RING_FILL@@": str(ring_fill),
        "@@SCORE_TEXT@@": escaped(score_text),
        "@@MASTERY_LABEL@@": escaped(mastery.get("label", "Developing")),
        "@@MASTERY_DETAIL@@": escaped(mastery.get("detail", "Keep retrieving, not rereading.")),
    }

    document = TEMPLATE
    for marker, value in replacements.items():
        document = document.replace(marker, value)
    return document


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark light">
  <title>@@TITLE@@ · ExplainGate</title>
  <style>
    :root {
      --ink: #070d1a;
      --ink-soft: #101a2c;
      --panel: rgba(18, 29, 48, 0.78);
      --panel-solid: #121d30;
      --line: rgba(255, 255, 255, 0.1);
      --cream: #fff4de;
      --muted: #aab7ca;
      --amber: #f4a340;
      --orange: #d97706;
      --coral: #ff7a66;
      --mint: #62d9b0;
      --shadow: 0 30px 80px rgba(0, 0, 0, 0.34);
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      overflow-x: hidden;
      color: var(--cream);
      background:
        radial-gradient(circle at 78% 8%, rgba(217, 119, 6, 0.16), transparent 28rem),
        radial-gradient(circle at 10% 42%, rgba(255, 122, 102, 0.08), transparent 24rem),
        var(--ink);
      font-family: Inter, ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      line-height: 1.6;
    }

    body::before {
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      opacity: 0.22;
      background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.12'/%3E%3C/svg%3E");
    }

    a { color: var(--amber); }

    .page {
      position: relative;
      width: min(1160px, calc(100% - 40px));
      margin: 0 auto;
      padding: 38px 0 72px;
    }

    .page > *, .hero > *, .metrics > *, .flow > *, .insight-grid > * { min-width: 0; }

    .topbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 24px;
      margin-bottom: 28px;
    }

    .brand { display: flex; align-items: center; gap: 13px; }
    .brand img { width: 48px; height: 48px; border-radius: 14px; box-shadow: 0 10px 28px rgba(217, 119, 6, 0.24); }
    .brand strong { display: block; font-size: 1rem; letter-spacing: 0.02em; }
    .brand small { color: var(--muted); }

    .mode {
      border: 1px solid rgba(244, 163, 64, 0.34);
      border-radius: 999px;
      padding: 7px 12px;
      color: var(--amber);
      background: rgba(244, 163, 64, 0.08);
      font-size: 0.75rem;
      font-weight: 750;
      letter-spacing: 0.14em;
    }

    .hero {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 230px;
      gap: 34px;
      align-items: center;
      overflow: hidden;
      padding: clamp(30px, 6vw, 68px);
      border: 1px solid var(--line);
      border-radius: 32px;
      background: linear-gradient(145deg, rgba(24, 38, 62, 0.94), rgba(10, 17, 31, 0.9));
      box-shadow: var(--shadow);
    }

    .eyebrow, .section-heading span, .next-steps span {
      color: var(--amber);
      font-size: 0.75rem;
      font-weight: 800;
      letter-spacing: 0.16em;
      text-transform: uppercase;
    }

    h1 {
      max-width: 820px;
      margin: 12px 0 10px;
      font-size: clamp(2.5rem, 7vw, 5.8rem);
      line-height: 0.98;
      letter-spacing: -0.055em;
      overflow-wrap: anywhere;
    }

    .subtitle { max-width: 700px; margin: 0; color: var(--muted); font-size: clamp(1rem, 2vw, 1.2rem); }

    .hero-summary {
      display: grid;
      gap: 8px;
      margin: 28px 0 0;
      padding: 0;
      list-style: none;
    }

    .hero-summary li { display: flex; gap: 10px; }
    .hero-summary li::before { content: "↗"; color: var(--coral); font-weight: 800; }

    .mastery { text-align: center; }
    .score-ring {
      display: grid;
      width: 174px;
      height: 174px;
      margin: 0 auto 18px;
      place-items: center;
      border-radius: 50%;
      background: conic-gradient(var(--amber) calc(var(--score) * 1%), rgba(255, 255, 255, 0.08) 0);
      box-shadow: 0 0 50px rgba(244, 163, 64, 0.16);
    }

    .score-core {
      display: grid;
      width: 142px;
      height: 142px;
      place-items: center;
      border-radius: 50%;
      background: var(--ink-soft);
      font-size: 2.6rem;
      font-weight: 820;
      letter-spacing: -0.04em;
    }

    .mastery strong { display: block; font-size: 1.05rem; }
    .mastery small { display: block; max-width: 190px; margin: 5px auto 0; color: var(--muted); }

    .metrics {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
      gap: 12px;
      margin: 18px 0 0;
    }

    .metric {
      padding: 20px 22px;
      border: 1px solid var(--line);
      border-radius: 18px;
      background: rgba(18, 29, 48, 0.66);
    }

    .metric strong { display: block; color: var(--cream); font-size: 1.8rem; line-height: 1.1; }
    .metric span { color: var(--muted); font-size: 0.88rem; }

    .section { margin-top: 58px; }
    .section-heading { margin-bottom: 20px; }
    .diagram-figure { margin: 0; border: 1px solid var(--line); border-radius: 22px; padding: 22px; }
    .diagram-figure svg { max-width: 100%; height: auto; display: block; color: var(--cream); }
    .diagram-figure figcaption { color: var(--muted); font-size: 0.9rem; margin-top: 14px; }
    .diagram-label { font-weight: 650; font-size: 13px; }
    .diagram-detail { font-size: 11px; fill: var(--muted); }
    .diagram-edge { font-size: 11px; fill: var(--muted); }
    .diagram-lane { font-size: 10px; letter-spacing: 0.12em; text-transform: uppercase; fill: var(--muted); }
    .section-heading h2, .next-steps h2 { margin: 4px 0 0; font-size: clamp(1.7rem, 4vw, 2.6rem); letter-spacing: -0.035em; }

    .flow {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 12px;
    }

    .flow-step, .insight-card {
      position: relative;
      min-height: 180px;
      padding: 24px;
      border: 1px solid var(--line);
      border-radius: 22px;
      background: var(--panel);
    }

    .step-number { color: var(--coral); font-size: 0.75rem; font-weight: 800; letter-spacing: 0.12em; }
    .flow-step h3, .insight-card h3 { margin: 28px 0 8px; font-size: 1.12rem; }
    .flow-step p, .insight-card p { margin: 0; color: var(--muted); }

    .insight-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 14px;
    }

    .insight-card { min-height: 210px; }
    .tag { display: inline-flex; border-radius: 999px; padding: 4px 9px; color: var(--mint); background: rgba(98, 217, 176, 0.09); font-size: 0.7rem; font-weight: 750; text-transform: uppercase; letter-spacing: 0.1em; }
    .insight-card h3 { margin-top: 24px; }

    .document-body { max-width: 900px; }
    .document-body h2, .document-body h3, .document-body h4, .document-body h5 {
      color: var(--cream);
      line-height: 1.22;
      letter-spacing: -0.02em;
    }
    .document-body h2 { margin: 54px 0 18px; font-size: 2rem; }
    .document-body h3 { margin: 38px 0 14px; font-size: 1.45rem; }
    .document-body h4, .document-body h5 { margin: 28px 0 10px; font-size: 1.12rem; }
    .document-body p, .document-body li, .document-body blockquote {
      color: #c8d2e1;
      font-size: 1.02rem;
      line-height: 1.78;
    }
    .document-body p { margin: 0 0 18px; }
    .document-body ul, .document-body ol { display: grid; gap: 8px; margin: 0 0 24px; padding-left: 28px; }
    .document-body blockquote {
      margin: 24px 0;
      padding: 16px 20px;
      border-left: 4px solid var(--amber);
      background: rgba(244, 163, 64, 0.07);
    }
    .document-body pre {
      max-width: 100%;
      margin: 20px 0 28px;
      overflow-x: auto;
      padding: 20px;
      border: 1px solid var(--line);
      border-radius: 16px;
      background: #07101f;
      color: #dce7f5;
      line-height: 1.62;
      tab-size: 2;
    }
    .document-body code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
    .document-body p code, .document-body li code {
      padding: 2px 6px;
      border-radius: 6px;
      background: rgba(255, 255, 255, 0.08);
      color: var(--cream);
      font-size: 0.92em;
    }

    .table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 22px; }
    table { width: 100%; border-collapse: collapse; background: var(--panel); }
    th, td { padding: 20px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
    thead th { color: var(--amber); font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase; }
    tbody th { min-width: 180px; color: var(--cream); }
    tbody td { min-width: 220px; color: var(--muted); }
    tbody tr:last-child th, tbody tr:last-child td { border-bottom: 0; }

    .questions { display: grid; gap: 10px; }
    details { border: 1px solid var(--line); border-radius: 18px; background: var(--panel); }
    summary { display: flex; gap: 16px; align-items: baseline; padding: 19px 22px; cursor: pointer; font-weight: 720; }
    summary span { color: var(--coral); font-size: 0.72rem; letter-spacing: 0.1em; }
    details p { margin: 0; padding: 0 22px 22px 54px; color: var(--muted); }

    .next-steps {
      display: grid;
      grid-template-columns: minmax(200px, 0.8fr) minmax(0, 1.2fr);
      gap: 34px;
      margin-top: 58px;
      padding: 30px;
      border: 1px solid rgba(244, 163, 64, 0.28);
      border-radius: 24px;
      background: linear-gradient(135deg, rgba(217, 119, 6, 0.14), rgba(255, 122, 102, 0.06));
    }

    .next-steps ol { display: grid; gap: 9px; margin: 0; padding-left: 22px; color: var(--muted); }

    footer {
      display: flex;
      justify-content: space-between;
      gap: 20px;
      margin-top: 54px;
      padding-top: 20px;
      border-top: 1px solid var(--line);
      color: var(--muted);
      font-size: 0.82rem;
    }

    footer code { color: var(--cream); }

    @media (max-width: 760px) {
      .page { width: calc(100% - 24px); max-width: calc(100vw - 24px); padding-top: 18px; }
      .topbar { align-items: flex-start; gap: 12px; }
      .mode { flex: 0 0 auto; }
      .hero { grid-template-columns: 1fr; padding: 28px; border-radius: 24px; }
      h1 { font-size: clamp(2.2rem, 12vw, 3.25rem); }
      .subtitle, .hero-summary li { overflow-wrap: anywhere; }
      .hero-summary li { position: relative; display: block; padding-left: 22px; }
      .hero-summary li::before { position: absolute; left: 0; }
      .mastery { display: grid; grid-template-columns: 130px 1fr; align-items: center; text-align: left; }
      .score-ring { width: 112px; height: 112px; margin: 0; }
      .score-core { width: 90px; height: 90px; font-size: 1.8rem; }
      .mastery small { margin-left: 0; }
      .metrics, .flow, .insight-grid { grid-template-columns: 1fr; }
      .next-steps { grid-template-columns: 1fr; }
      footer { flex-direction: column; }
    }

    @media (max-width: 480px) {
      .topbar { flex-direction: column; }
      .hero { padding: 24px; }
    }

    @media print {
      :root { --ink: #ffffff; --ink-soft: #ffffff; --panel: #ffffff; --cream: #172033; --muted: #4b5568; --line: #d9dee8; }
      body { background: #ffffff; }
      body::before { display: none; }
      .page { width: 100%; padding: 0; }
      .hero, .flow-step, .insight-card, table, details, .metric { box-shadow: none; background: #ffffff; }
      .hero { break-inside: avoid; }
      .section { margin-top: 36px; }
    }
  </style>
</head>
<body>
  <main class="page">
    <header class="topbar">
      <div class="brand">
        <img src="@@ICON@@" alt="">
        <div><strong>ExplainGate</strong><small>You can't ship what you can't explain.</small></div>
      </div>
      <span class="mode">@@MODE@@</span>
    </header>

    <section class="hero">
      <div>
        <span class="eyebrow">Visual learning artifact · @@DATE@@</span>
        <h1>@@TITLE@@</h1>
        <p class="subtitle">@@SUBTITLE@@</p>
        @@SUMMARY@@
      </div>
      <aside class="mastery" aria-label="Mastery status">
        <div class="score-ring" style="--score: @@RING_FILL@@"><div class="score-core">@@SCORE_TEXT@@</div></div>
        <div><strong>@@MASTERY_LABEL@@</strong><small>@@MASTERY_DETAIL@@</small></div>
      </aside>
    </section>

    @@METRICS@@
    @@MECHANISM@@
    @@DIAGRAM@@
    @@DOCUMENT@@
    @@INSIGHTS@@
    @@DECISIONS@@
    @@QUESTIONS@@
    @@NEXT_STEPS@@

    <footer>
      <span>Source · @@SOURCE@@</span>
      <span>Generated by ExplainGate</span>
    </footer>
  </main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Render a self-contained ExplainGate learning artifact.")
    parser.add_argument("--input", required=True, help="Artifact JSON file, or - for stdin")
    parser.add_argument("--output", required=True, help="Destination HTML file, or - for stdout")
    args = parser.parse_args()

    if args.input == "-":
        payload = json.load(sys.stdin)
    else:
        payload = json.loads(Path(args.input).expanduser().read_text(encoding="utf-8"))

    document = render(payload)
    if args.output == "-":
        print(document)
        return

    output = Path(args.output).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(document, encoding="utf-8")
    markdown = load_document_markdown(payload)
    if markdown:
        output.with_suffix(".md").write_text(str(markdown), encoding="utf-8")
    print(output.resolve())


if __name__ == "__main__":
    main()
