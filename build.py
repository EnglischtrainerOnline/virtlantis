#!/usr/bin/env python3
"""Builds the Virtlantis site: content/*.md -> *.html in this folder.

    pip install markdown
    python3 build.py

Set UNDER_CONSTRUCTION to False at launch: it removes the banner and lets
search engines index the site.
"""
import html
import pathlib
import re
import sys

import markdown

UNDER_CONSTRUCTION = True

ROOT = pathlib.Path(__file__).parent
FLICKR = "https://live.staticflickr.com/"
IMAGES = {
    "beach": "65535/52331848535_3a5ce30f9c_b.jpg",
    "campus": "65535/52335692819_dfbd3c3a13_b.jpg",
    "club": "65535/48023046278_2d3518b902_b.jpg",
    "trail": "7445/13141240593_4cba4b8295_b.jpg",
    "lab": "5329/31212302076_6e5ab3fc51_b.jpg",
    "sea": "65535/52669005193_63118a6505_b.jpg",
    "gateway": "gateway/sl-island.svg",
}
NAV = [("worlds", "Worlds"), ("learn", "Learn"), ("teach", "Teach"),
       ("blog", "Blog"), ("library", "Library")]
FOOTER = [
    ("Virtlantis", [("worlds", "Worlds"), ("holodeck", "The Holodeck"), ("learn", "Learn"),
                    ("gateway/", "Learning Gateway"), ("teach", "Teach"), ("start-here", "Start Here"), ("faq", "FAQ")]),
    ("Share and Create", [("blog", "Community Blog"), ("recipes", "Activity Recipes"),
                          ("library", "Shared Library"), ("prompts", "Prompt Library"),
                          ("contribute", "Contribute to the Library"),
                          ("creators", "Creators and Projects"), ("prim-man", "Create With Prim Man"),
                          ("create", "Create with Prompts"), ("write-a-prompt", "How to Write a Prompt")]),
    ("About", [("about", "About and History"), ("community", "Community"),
               ("events", "Events and Activities"), ("get-involved", "Get Involved")]),
]


def img(name):
    path = IMAGES[name]
    return path if path.startswith("gateway/") else FLICKR + path


def md(text):
    text = re.sub(r"^\^ (.+)$", r'<p class="kicker">\1</p>\n', text, flags=re.M)
    text = re.sub(r"^~ (.+)$", r"\1\n{: .meta}\n", text, flags=re.M)
    out = markdown.markdown(text, extensions=["tables", "attr_list", "sane_lists"])
    return out.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def icon_svg(name):
    svg = (ROOT / "assets/icons" / f"{name}.svg").read_text(encoding="utf-8")
    svg = re.sub(r"<!--.*?-->|\s(?:class|width|height)=\"[^\"]*\"(?=[^>]*viewBox)", "", svg, flags=re.S)
    return f'<span class="icon" aria-hidden="true">{svg.strip()}</span>'


def sections(parts):
    """Group top-level parts into sections: a new one starts at each h2 or rule.

    Text-only sections get the heading beside the text; sections with cards or
    images keep the heading above and use the full width.
    """
    found = [{"head": "", "body": [], "wide": False, "rule": False}]
    for kind, text in parts:
        pieces = [text] if kind else re.split(r"(?=<h2>)|(?=<hr />)|(?<=<hr />)", text)
        for piece in pieces:
            if not piece.strip():
                continue
            if not kind and piece.strip() == "<hr />":
                found.append({"head": "", "body": [], "wide": False, "rule": True})
                continue
            if not kind and piece.lstrip().startswith("<h2>"):
                head, rest = piece.split("</h2>", 1)
                if found[-1]["head"] or found[-1]["body"]:
                    found.append({"head": "", "body": [], "wide": False, "rule": False})
                found[-1]["head"] = head.strip() + "</h2>"
                piece = rest
            found[-1]["body"].append(piece)
            found[-1]["wide"] |= kind in ("grid", "split", "discord", "faq")
    out = []
    for s in found:
        body = "\n".join(s["body"]).strip()
        if not (s["head"] or body):
            continue
        css = ("wide" if s["wide"] else "side" if s["head"] else "plain") + (" rule" if s["rule"] else "")
        out.append(f'<section class="{css}">{s["head"]}\n<div class="flow">{body}</div></section>')
    return "\n".join(out)


def render(lines, top=False):
    """Render markdown plus nested ::: blocks. Returns (html, child_count)."""
    out, buf, blocks, i = [], [], 0, 0

    def flush():
        if "".join(buf).strip():
            out.append(("", md("\n".join(buf))))
        buf.clear()

    while i < len(lines):
        line = lines[i]
        if not line.startswith("::: "):
            buf.append(line)
            i += 1
            continue
        flush()
        depth, j = 1, i + 1
        while depth:
            if j >= len(lines):
                sys.exit(f"Unclosed block: {line}")
            if lines[j].startswith("::: "):
                depth += 1
            elif lines[j].strip() == ":::":
                depth -= 1
            j += 1
        inner, count = render(lines[i + 1:j - 1])
        kind, _, arg = line[4:].strip().partition(" ")
        blocks += 1
        icon = icon_svg(arg) if arg and kind in ("card", "dark") else ""
        if kind == "grid":
            out.append((kind, f'<div class="grid n{count}">{inner}</div>'))
        elif kind == "card":
            out.append((kind, f'<div class="card">{icon}{inner}</div>'))
        elif kind == "dark":
            out.append((kind, f'<div class="card dark">{icon}{inner}</div>'))
        elif kind == "note":
            out.append((kind, f'<div class="note">{inner}</div>'))
        elif kind == "split":
            out.append((kind, f'<div class="split"><div class="card">{inner}</div>'
                       f'<img src="{img(arg)}" alt="" loading="lazy"></div>'))
        elif kind == "tile":
            out.append((kind, f'<div class="tile"><img src="{img(arg)}" alt="" loading="lazy">{inner}</div>'))
        elif kind == "faq":
            out.append((kind, f"<details><summary>{html.escape(arg)}</summary>{inner}</details>"))
        elif kind == "placeholder":
            out.append((kind, f'<div class="placeholder">{html.escape(arg)}</div>'))
        elif kind == "discord":
            out.append((kind, f'<div class="split"><div class="card">{inner}</div>'
                       '<div class="embed" data-discord="1219253414030999672">'
                       '<p>The live panel is loaded from Discord, which then receives your IP address.</p>'
                       '<button type="button" class="btn">Show who is online</button></div></div>'))
        else:
            sys.exit(f"Unknown block: {kind}")
        i = j
    flush()
    return sections(out) if top else "\n".join(text for _, text in out), blocks


def page(slug, meta, body):
    e = html.escape
    link = lambda s, t: f'<a href="{s if s.endswith("/") else s + ".html"}"{" aria-current=page" if s == slug else ""}>{t}</a>'
    nav = "".join(link(s, t) for s, t in NAV)
    cols = "".join(f"<div><h2>{h}</h2><ul>" + "".join(f"<li>{link(s, t)}</li>" for s, t in items)
                   + "</ul></div>" for h, items in FOOTER)
    home = slug == "index"
    title = "Virtlantis: a free virtual learning community" if home else f"{meta['title']} | Virtlantis"
    # The Learning Gateway used to live at this address: send its old links on.
    forward = ("<script>if(location.hash.length>1&&location.hash!=='#main')"
               "location.replace('gateway/'+location.hash)</script>") if home else ""
    robots = '<meta name="robots" content="noindex">' if UNDER_CONSTRUCTION else ""
    banner = ('<p class="construction"><strong>Under construction.</strong> '
              "<span>This site is being built. Details may change.</span></p>") if UNDER_CONSTRUCTION else ""
    desc = meta.get("desc", meta.get("lead", ""))
    reading = ' class="reading"' if slug.startswith(("post-", "recipe-")) else ""
    lead = f'<p class="lead">{e(meta["lead"])}</p>' if "lead" in meta else ""
    actions = md(meta["actions"]) if "actions" in meta else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{forward}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<meta name="theme-color" content="#0F2A3A">
<link rel="stylesheet" href="assets/style.css">
</head>
<body{reading}>
<a class="skip" href="#main">Skip to content</a>
{banner}
<header class="nav"><a class="brand" href="index.html">Virtlantis</a><nav aria-label="Main">{nav}</nav></header>
<main id="main">
<section class="hero{' home' if home else ''}" style="--img:url('{img(meta['img'])}')">
<div><p class="kicker">{e(meta['kicker'])}</p><h1>{e(meta['h1'])}</h1>
{lead}{actions}</div>
</section>
<div class="body">
{body}
</div>
</main>
<footer>
<div class="cols">{cols}<div><h2>Find Us</h2><ul><li>In-world: Kip Yellowjacket</li>
<li><a href="mailto:info@virtlantis.com">info@virtlantis.com</a></li>
<li>{link('discord', 'Discord')}</li><li>{link('contact', 'Contact')}</li>
<li>Adults 18+</li></ul></div></div>
<p class="fine">Free and public since 2006 · <a href="https://www.paypal.me/virtlantis">Donate via PayPal</a></p>
</footer>
<script src="assets/site.js" defer></script>
</body>
</html>
"""


def main():
    slugs = set()
    for src in sorted((ROOT / "content").glob("*.md")):
        head, _, text = src.read_text(encoding="utf-8").partition("\n===\n")
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        body, _ = render(text.splitlines(), top=True)
        (ROOT / f"{src.stem}.html").write_text(page(src.stem, meta, body), encoding="utf-8")
        slugs.add(src.stem)
    bad = []
    for slug in slugs:
        text = (ROOT / f"{slug}.html").read_text(encoding="utf-8")
        for target in re.findall(r'href="([\w-]+)\.html"', text):
            if target not in slugs:
                bad.append(f"{slug}.html -> {target}.html")
    if bad:
        sys.exit("Broken links:\n" + "\n".join(sorted(set(bad))))
    print(f"Built {len(slugs)} pages, no broken internal links.")


if __name__ == "__main__":
    main()
