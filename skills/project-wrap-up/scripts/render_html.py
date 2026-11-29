#!/usr/bin/env python3
"""Render WRAP-UP.md into a self-contained WRAP-UP.html.

    uv run --no-project --with markdown python render_html.py [WRAP-UP.md] [-o WRAP-UP.html]

(no uv: `pip install markdown`, then plain `python3`). The page has no external
loads, so it still opens offline years later, e.g. from a Zenodo archive.
"""
import argparse
import html
import os
import re
import sys

try:
    import markdown
except ImportError:
    sys.exit("Needs the 'markdown' package: run with `uv run --no-project --with markdown python render_html.py`, "
             "or `pip install markdown` first.")

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def style_tree(m):
    """In ```tree blocks: directories bold, `# comments` dimmed."""
    lines = []
    for line in m.group(1).split("\n"):
        code, sep, comment = line.partition("#")
        code = re.sub(r"([^\s│├└─]+/)", r"<b>\1</b>", code)
        lines.append(code + (f'<span class="c">#{comment}</span>' if sep else ""))
    return '<pre class="tree"><code>' + "\n".join(lines) + "</code></pre>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?", default="WRAP-UP.md")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    out = a.out or os.path.splitext(a.src)[0] + ".html"
    md_text = open(a.src, encoding="utf-8").read()

    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "sane_lists", "toc"])
    body = re.sub(r'<pre><code class="language-tree">(.*?)</code></pre>', style_tree, body, flags=re.S)

    m = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    title = re.sub(r"<[^>]+>", "", m.group(1)) if m else "Project wrap-up"
    if m:
        body = body.replace(m.group(0), "", 1)

    # the italic line under the title goes in the header
    meta = ""
    mm = re.match(r"\s*<p><em>(.*?)</em></p>", body, re.S)
    if mm:
        meta, body = f'<p class="meta">{mm.group(1)}</p>', body[mm.end():]

    parts = re.split(r'(?=<h2[^>]*>)', body)
    toc, sections = [], []
    for p in parts[1:]:
        h = re.match(r'<h2(?: id="([^"]*)")?>(.*?)</h2>', p, re.S)
        toc.append(f'<a href="#{h.group(1)}">{re.sub(r"<[^>]+>", "", h.group(2))}</a>')
        sections.append(f"<section>{p}</section>")
    # a trailing <hr> + footer line in the markdown ends up in the last section; lift it out
    foot = ""
    if sections:
        fm = re.search(r"<hr\s*/?>\s*(<p>.*?</p>)\s*</section>$", sections[-1], re.S)
        if fm:
            foot = fm.group(1)
            sections[-1] = sections[-1][:fm.start()] + "</section>"

    css = open(os.path.join(ASSETS, "report.css"), encoding="utf-8").read()
    js = open(os.path.join(ASSETS, "report.js"), encoding="utf-8").read()
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{css}</style></head>
<body>
<header class="top"><div class="top-in"><div class="kicker">Project wrap-up</div><h1>{m.group(1) if m else html.escape(title)}</h1>
{meta}
</div></header>
<div class="layout"><aside class="toc"><div class="toc-h">Contents</div>{"".join(toc)}</aside>
<main>{parts[0]}{"".join(sections)}</main></div>
<footer>{foot}<p>Generated from <code>{html.escape(os.path.basename(a.src))}</code>; edit the markdown and re-render rather than editing this file.</p></footer>
<script>{js}</script>
</body></html>
"""
    open(out, "w", encoding="utf-8").write(page)
    print(f"wrote {out}  ({len(sections)} sections, {len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
