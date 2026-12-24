#!/usr/bin/env python3
"""Writes the site menu, breadcrumbs and shared head links into every page.

The menu is defined once below. Run `python3 scripts/update_nav.py` after adding a
page (and add the page to PAGES), and every page gets the same menu, with the
current section marked. The script only rewrites the <nav class="site-nav"> block,
the breadcrumb line and the favicon/touch-icon links; page content is not touched.
"""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parents[1]

# Menu: (key, label, href) for a plain link, or (key, label, [items]) for a sub-menu.
# Item: (label, href), ("label", text) for a small heading, or ("hr", "").
# Research returns to the menu once its records are approved (see docs/si-ux).
MENU = [
    ("home", "Home", "index.html"),
    ("texts", "Textual Studies", [
        ("label", "Bhāgavata Purāṇa"),
        ("Series and Episode Index", "episodes.html"),
        ("Verse Index", "verse-index.html"),
        ("Concept Index", "concept-index.html"),
        ("Sanskrit Terms", "sanskrit-terms.html"),
        ("Sanskrit Text & Grammar", "sanskrit-grammar.html"),
        ("hr", ""),
        ("Method and Sources", "method.html"),
        ("Corrections Log", "corrections.html"),
    ]),
    ("teaching", "Teaching & Learning", [
        ("Teaching", "teaching-learning.html"),
        ("Reading guides", "teaching-learning.html#reading-guides"),
        ("Study pathways", "teaching-learning.html#study-pathways"),
        ("Seminars", "seminars/"),
        ("Bhagavad Gītā Ślokas app", "bhagavad-gita-slokas/"),
    ]),
    ("public", "Public Scholarship", [
        ("Indic Minds", "indic-minds.html"),
        ("Indic Wisdom", "indic-wisdom.html"),
        ("YouTube channel", "https://www.youtube.com/@Sattva-Intelligence"),
        ("hr", ""),
        ("label", "Other initiatives"),
        ("Jyotiṣa projects", "indic-wisdom.html#jyotisa"),
    ]),
    ("about", "About", "about.html"),
    ("search", "Search", "search.html"),
]

BP = ("Bhāgavata Purāṇa", "episodes.html")
HOME = ("Home", "index.html")

# page: (menu section, breadcrumb trail; the last entry is the current page)
PAGES = {
    "index.html": ("home", None),
    "about.html": ("about", [HOME, ("About", None)]),
    "search.html": ("search", [HOME, ("Search", None)]),
    "copyright.html": (None, [HOME, ("Copyright and Use", None)]),
    "research.html": (None, [HOME, ("Research & Publications", None)]),
    "episodes.html": ("texts", [HOME, ("Bhāgavata Purāṇa: Episode Index", None)]),
    "verse-index.html": ("texts", [HOME, BP, ("Verse Index", None)]),
    "concept-index.html": ("texts", [HOME, BP, ("Concept Index", None)]),
    "sanskrit-terms.html": ("texts", [HOME, BP, ("Sanskrit Terms", None)]),
    "sanskrit-grammar.html": ("texts", [HOME, BP, ("Sanskrit Text & Grammar", None)]),
    "method.html": ("texts", [HOME, ("Method and Sources", None)]),
    "corrections.html": ("texts", [HOME, ("Corrections Log", None)]),
    "episode-13-research.html": ("texts", [HOME, BP, ("Episode 13", "episode-13.html"), ("Research companion", None)]),
    "teaching-learning.html": ("teaching", [HOME, ("Teaching & Learning", None)]),
    "indic-minds.html": ("public", [HOME, ("Indic Minds", None)]),
    "indic-wisdom.html": ("public", [HOME, ("Indic Wisdom", None)]),
    "indic-wisdom-01.html": ("public", [HOME, ("Indic Wisdom", "indic-wisdom.html"), ("Why Achievement Is Not Enough", None)]),
}
for n in range(1, 14):
    PAGES[f"episode-{n:02d}.html"] = ("texts", [HOME, BP, (f"Episode {n}", None)])

SITE = "https://lokpokhrel11.github.io/Sattva-Intelligence.ai/"
OG_IMAGE = SITE + "images/app-icon-512.png"


def social_tags(page, s):
    """Link-preview tags for pages that lack them; existing tags are left alone."""
    if 'property="og:title"' in s and 'property="og:image"' in s:
        return s
    t = re.search(r"<title>(.*?)</title>", s, re.S)
    d = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', s, re.S)
    title = re.sub(r"\s+", " ", t.group(1)).strip() if t else "Sattva Intelligence"
    desc = re.sub(r"\s+", " ", d.group(1)).strip() if d else ""
    url = SITE + ("" if page == "index.html" else page)
    tags = []
    if 'property="og:title"' not in s:
        tags += ['<meta property="og:type" content="website">', f'<meta property="og:site_name" content="Sattva Intelligence">',
                 f'<meta property="og:title" content="{title}">', f'<meta property="og:description" content="{desc}">',
                 f'<meta property="og:url" content="{url}">', '<meta name="twitter:card" content="summary">']
    if 'property="og:image"' not in s:
        tags.append(f'<meta property="og:image" content="{OG_IMAGE}">')
    return s.replace("</head>", "\n".join(tags) + "\n</head>", 1)


ICONS = ('<link rel="icon" type="image/svg+xml" href="images/app-icon.svg">\n'
         '<link rel="apple-touch-icon" href="images/app-icon-180.png">')


def esc(s):
    return html.escape(s, quote=False)


def menu_html(page, section, prefix=""):
    def u(h):
        return h if h.startswith(("http:", "https:")) else prefix + h
    out = ['<nav class="site-nav" id="site-nav" aria-label="Main navigation">']
    for key, label, target in MENU:
        if isinstance(target, str):
            cur = ' aria-current="page"' if target == page else ""
            cls = ' class="nav-search"' if key == "search" else ""
            out.append(f'<a href="{u(target)}"{cls}{cur}>{esc(label)}</a>')
            continue
        mid = f"nav-{key}"
        out.append(f'<div class="nav-group{" is-current" if key == section else ""}">'
                   f'<button class="nav-top" type="button" aria-expanded="false" aria-controls="{mid}">{esc(label)}</button>'
                   f'<div class="nav-menu" id="{mid}">')
        for a, b in target:
            if section == "teaching" and key == "public" and (a in ("hr", "label") or "#jyotisa" in b):
                continue
            if a == "label":
                out.append(f'<p class="nav-label">{esc(b)}</p>')
            elif a == "hr":
                out.append('<hr>')
            else:
                cur = ' aria-current="page"' if b == page else ""
                out.append(f'<a href="{u(b)}"{cur}>{esc(a)}</a>')
        out.append('</div></div>')
    out.append('</nav>')
    return "\n".join(out)


def crumbs_html(trail, prefix=""):
    parts = []
    for label, href in trail:
        parts.append(f'<a href="{prefix + href if href else href}">{esc(label)}</a>' if href else f'<span aria-current="page">{esc(label)}</span>')
    return '<nav class="breadcrumb" aria-label="Breadcrumb">' + ' <span aria-hidden="true">›</span> '.join(parts) + '</nav>'


def run():
    changed = []
    for page, (section, trail) in PAGES.items():
        path = ROOT / page
        s = path.read_text(encoding="utf-8")
        before = s
        # 1. menu
        s, n = re.subn(r'<nav class="site-nav" id="site-nav"[^>]*>.*?</nav>', lambda m: menu_html(page, section), s, count=1, flags=re.S)
        if n != 1:
            raise SystemExit(f"{page}: site menu not found")
        # 2. breadcrumb: replace an existing one, or add it before the page head's first eyebrow
        s = re.sub(r'\n?<nav class="breadcrumb" aria-label="Breadcrumb">.*?</nav>\n?', "\n", s, flags=re.S)
        if trail:
            m = re.search(r'<header class="page-head[^"]*"[^>]*>', s)
            if not m:
                raise SystemExit(f"{page}: page head not found")
            end = s.find("</header>", m.end())
            eb = s.find('<p class="eyebrow"', m.end(), end)
            if eb < 0:
                c = re.search(r'<div class="container[^"]*">', s[m.end():end])
                eb = m.end() + c.end() if c else m.end()
            s = s[:eb] + crumbs_html(trail) + "\n" + s[eb:]
        # 3. favicon and touch icon on every page
        if s.count(ICONS) != 1 or len(re.findall(r'<link rel="(?:icon|apple-touch-icon)"', s)) != 2:
            s = re.sub(r'\n?<link rel="(?:icon|apple-touch-icon)"[^>]*>', "", s)
            s = s.replace("</head>", ICONS + "\n</head>", 1)
        # 4. link-preview tags where missing
        s = social_tags(page, s)
        if s != before:
            path.write_text(s, encoding="utf-8")
            changed.append(page)
    missing = sorted(p.name for p in ROOT.glob("*.html") if p.name not in PAGES and not p.name.startswith(("google", "canto-")))
    if missing:
        raise SystemExit("pages not in PAGES: " + ", ".join(missing))
    print(f"updated {len(changed)} pages")


if __name__ == "__main__":
    run()
