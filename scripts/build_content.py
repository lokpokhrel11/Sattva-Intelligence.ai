#!/usr/bin/env python3
"""Builds the parts of pages that repeat facts kept in content/*.json.

Facts are typed once, in content/episodes.json, content/courses.json and
content/corrections.json. This
script writes them into the marked regions of the pages:

  episodes.html  <!-- BUILD:episode-count -->, <!-- BUILD:canto-cards -->,
                 <!-- BUILD:canto-list -->, <!-- BUILD:episode-rows -->
  index.html     <!-- BUILD:latest-episode -->, <!-- BUILD:latest-scholarship -->,
                 <!-- BUILD:upcoming-teaching -->
  episode-NN.html  <!-- BUILD:episode-facts -->, <!-- BUILD:episode-nav -->
  corrections.html <!-- BUILD:corrections-rows -->

Each region ends with <!-- /BUILD -->. Text outside the regions is never touched.
It also checks the records against the pages and writes any disagreement to
docs/content-conflicts.md, for the author to resolve. Nothing is corrected
automatically.

  python3 scripts/build_content.py          build and report
  python3 scripts/build_content.py --check  fail if a page is out of date (CI)
"""
from pathlib import Path
from html import escape, unescape
import datetime as dt
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
NUM = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve",
       "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty"]


def load(name):
    return json.loads((ROOT / "content" / name).read_text(encoding="utf-8"))


def e(s):
    return escape(s, quote=False)


def nice_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def ranges(nums):
    nums = sorted(set(nums))
    out, start = [], None
    for i, n in enumerate(nums):
        if start is None:
            start = n
        if i + 1 == len(nums) or nums[i + 1] != n + 1:
            out.append(f"{start}" if start == n else f"{start}–{n}")
            start = None
    return out


def join_words(parts):
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def span(ep):
    a, b = ep["chapters"]
    return f"{ep['canto']}.{a}" if a == b else f"{ep['canto']}.{a}–{b}"


# ---------------------------------------------------------------- generators
def episode_rows(eps):
    rows = []
    for ep in sorted(eps, key=lambda x: x["number"]):
        rows.append(
            f'<tr>\n<td>{ep["number"]}</td>\n<td><a href="{ep["page"]}"><strong>{e(ep["title"])}</strong></a></td>\n'
            f'<td>{e(ep["coverage"])}</td>\n<td>{e(ep["sources"])}</td>\n'
            f'<td><time datetime="{ep["published"]}">{nice_date(ep["published"])}</time></td>\n'
            f'<td><a href="https://youtu.be/{ep["video"]}">Watch</a></td>\n</tr>')
    return "\n".join(rows)


def episode_count(eps):
    n = len(eps)
    word = NUM[n] if n < len(NUM) else str(n)
    return f'<p>{word} episodes listed, with confirmed video links and publication dates.</p>'


def cantos(eps):
    by = {}
    for ep in eps:
        by.setdefault(ep["canto"], []).append(ep)
    return dict(sorted(by.items()))


def canto_cards(eps):
    cards = []
    for canto, group in cantos(eps).items():
        chapters = [c for ep in group for c in range(ep["chapters"][0], ep["chapters"][1] + 1)]
        ch = ranges(chapters)
        epis = ranges([ep["number"] for ep in group])
        noun = "Chapter" if len(ch) == 1 and "–" not in ch[0] else "Chapters"
        label = "Episode" if len(epis) == 1 and "–" not in epis[0] else "Episodes"
        cards.append(f'<div class="card"><h3>Canto {canto}</h3><p>{noun} {join_words(ch)} '
                     f'{"is" if noun == "Chapter" else "are"} covered in {label} {join_words(epis)}.</p>'
                     f'<p><a href="canto-{canto}.html">Canto {canto} page</a> · <a href="#canto-{canto}-episodes">Episodes below</a></p></div>')
    return "\n".join(cards)


def canto_list(eps):
    out = []
    for canto, group in cantos(eps).items():
        group = sorted(group, key=lambda x: (x["chapters"][0], x["chapters"][1], x["number"]))
        links = " · ".join(f'<a href="{ep["page"]}">Episode {ep["number"]} ({span(ep)})</a>' for ep in group)
        out.append(f'<h3 id="canto-{canto}-episodes">Canto {canto}</h3>\n<p>{links}.</p>')
    return "\n".join(out)


def latest_episode(eps):
    ep = max(eps, key=lambda x: (x["published"], x["number"]))
    return (f'<p><strong>Latest episode:</strong> <a href="{ep["page"]}">Episode {ep["number"]} — {e(ep["title"])}</a> '
            f'(<a href="https://youtu.be/{ep["video"]}">watch on YouTube</a>).</p>')


def upcoming_teaching(courses, today):
    items = []
    for c in sorted(courses, key=lambda x: (x["status"] == "accepted-dates-pending", x["starts"])):
        if c["status"] in ("completed", "archived"):
            continue
        items.append(f'<li><strong>{e(c["institution"])}, {e(c["unit"])}</strong>: <em>{e(c["title"])}</em>. '
                     f'{e(c["when"])}. <a href="{c["detail"]}">Course details</a></li>')
    return '<ul class="teaching-list">\n' + "\n".join(items) + "\n</ul>"


def text_order(eps):
    return sorted(eps, key=lambda x: (x["canto"], x["chapters"][0], x["chapters"][1], x["number"]))


def episode_facts(ep, eps, corrections):
    n_corr = sum(1 for c in corrections if c.get("episode") == ep["number"])
    corr = (f'<a href="corrections.html">{n_corr} recorded</a>' if n_corr else
            'None recorded in the <a href="corrections.html">Corrections Log</a>')
    return ('<dl class="ep-facts">\n'
            f'<div><dt>Episode</dt><dd>{ep["number"]} of {len(eps)}</dd></div>\n'
            f'<div><dt>Text covered</dt><dd>{e(ep["coverage"])}</dd></div>\n'
            f'<div><dt>Video published</dt><dd><time datetime="{ep["published"]}">{nice_date(ep["published"])}</time> · '
            f'<a href="https://youtu.be/{ep["video"]}">Watch</a></dd></div>\n'
            f'<div><dt>Primary sources</dt><dd>{e(ep["sources"])}</dd></div>\n'
            f'<div><dt>Corrections</dt><dd>{corr}</dd></div>\n'
            '</dl>')


def nav_link(ep, direction, label):
    arrow_l, arrow_r = ("← ", "") if direction == "prev" else ("", " →")
    return (f'<a class="ep-nav-{direction}" href="{ep["page"]}"><small>{arrow_l}{label}{arrow_r}</small>'
            f'Episode {ep["number"]}: {e(ep["title"])} <span>({span(ep)})</span></a>')


def episode_nav(ep, eps):
    pub = sorted(eps, key=lambda x: x["number"])
    txt = text_order(eps)
    def pair(order, prev_label, next_label, empty_prev, empty_next):
        i = order.index(ep)
        prev = nav_link(order[i - 1], "prev", prev_label) if i > 0 else f'<span class="ep-nav-empty">{empty_prev}</span>'
        nxt = nav_link(order[i + 1], "next", next_label) if i + 1 < len(order) else f'<span class="ep-nav-empty">{empty_next}</span>'
        return prev + "\n" + nxt
    return ('<section class="section ep-nav-section"><div class="container">\n'
            '<nav class="episode-nav" aria-label="Episode navigation">\n'
            '<h2 class="ep-nav-title">Continue the series</h2>\n'
            '<p class="ep-nav-label">In publication order</p>\n<div class="ep-nav-row">\n'
            + pair(pub, "Previous episode", "Next episode", "First episode of the series", "Latest episode so far") +
            '\n</div>\n<p class="ep-nav-label">In the order of the text</p>\n<div class="ep-nav-row">\n'
            + pair(txt, "Earlier passage", "Later passage", "Earliest passage covered so far", "Latest passage covered so far") +
            f'\n</div>\n<p class="ep-nav-all"><a href="episodes.html">All episodes</a> · <a href="episodes.html#canto-{ep["canto"]}-episodes">Canto {ep["canto"]} episodes</a></p>\n'
            '</nav>\n</div></section>')


def show_date(d):
    """2026-08 -> August 2026; full dates stay as written."""
    if re.fullmatch(r"\d{4}-\d\d", d):
        return dt.date(int(d[:4]), int(d[5:]), 1).strftime("%B %Y")
    return d


def corrections_rows(corrections):
    return "\n".join(
        f'<tr><td data-sort="{e(c["date"])}">{e(show_date(c["date"]))}</td><td>{e(c["episode_label"])}</td><td>{e(c["stated"])}</td>'
        f'<td>{e(c["correction"])}</td><td>{e(c["status"])}</td></tr>' for c in corrections)


def latest_scholarship(eps, count=3):
    items = []
    for ep in sorted(eps, key=lambda x: (x["published"], x["number"]), reverse=True)[:count]:
        items.append(f'<li><span class="when"><time datetime="{ep["published"]}">{nice_date(ep["published"])}</time></span>'
                     f'<a href="{ep["page"]}">Episode {ep["number"]}: {e(ep["title"])}</a>'
                     f'<span class="what">Bhāgavata Purāṇa, {e(ep["coverage"])}</span></li>')
    return '<ul class="latest-list">\n' + "\n".join(items) + "\n</ul>"


STATUS_LABEL = {"registration-open": "Registration open", "confirmed": "Confirmed",
                "accepted-dates-pending": "Accepted · dates to come", "completed": "Completed", "archived": "Archived"}


def course_materials(slug):
    """Reuse the session titles and current resources on each companion page."""
    url = f"teaching/courses/{slug}-2027.html"
    source = (ROOT / url).read_text(encoding="utf-8")
    sessions = re.findall(r'<details class="session"[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', source, re.S)
    if not sessions:
        raise ValueError(f"No sessions in {url}")
    rows = []
    for title, body in sessions:
        resources = re.search(r'<ul class="materials">(.*?)</ul>', body, re.S)[1]
        links = re.findall(r'<a .*?</a>', resources, re.S)
        links = [a.replace('href="../', 'href="teaching/') for a in links]
        rows.append('<li>' + title + (' · ' + ' · '.join(links) if links else '') + '</li>')
    note = re.search(r'<h2>[^<]+</h2>\s*(<p>.*?</p>)\s*<ol class="sessions">', source, re.S)[1]
    return "\n".join([note, '<ul>', *rows, '</ul>',
                      f'<p><a href="{url}">View slides and recording availability →</a></p>'])


def course_jump(courses):
    links = [f'<a href="#{c["section"]}">{e(c["short"])}</a>' for c in courses]
    links.insert(3, '<a href="#reading-guides">Reading guides</a>')
    links.append('<a href="#study-pathways">Study pathways</a>')
    return "\n".join(links)


def course_status(c):
    return f'<p class="status-label status-{c["status"]}">{STATUS_LABEL[c["status"]]}</p>'


def indic_minds_status(im):
    pub = [x["number"] for x in im["episodes"] if x["status"] == "published"]
    plan = [x["number"] for x in im["episodes"] if x["status"] == "planned"]
    def words(nums, one, many):
        r = ranges(nums)
        return (one if len(nums) == 1 else many) + " " + join_words(r)
    parts = []
    if pub:
        parts.append(f'{words(pub, "Episode", "Episodes")} {"is" if len(pub) == 1 else "are"} published.')
    if plan:
        parts.append(f'{words(plan, "Episode", "Episodes")} {"is" if len(plan) == 1 else "are"} planned and will be added as '
                     f'{"it is" if len(plan) == 1 else "they are"} scripted, verified against source translations, and recorded.')
    return "<p>" + " ".join(parts) + "</p>"


def indic_minds_episodes(im):
    def title(x):
        return e(x["title"]) + (f' <span class="subtitle">({e(x["subtitle"])})</span>' if x["subtitle"] else "")
    pub = [x for x in im["episodes"] if x["status"] == "published"]
    plan = [x for x in im["episodes"] if x["status"] == "planned"]
    out = [f'<div class="episode-index">\n<h2>{e(im["season"])}</h2>']
    if pub:
        rows = []
        for x in pub:
            watch = (f'<a href="https://youtu.be/{x["video"]}">Watch</a>' if x.get("video")
                     else '<a href="https://www.youtube.com/@Sattva-Intelligence">On the YouTube channel</a>')
            rows.append(f'<tr><td>{x["number"]}</td><td><strong>{title(x)}</strong></td><td>{e(x["sources"])}</td><td>{watch}</td></tr>')
        out.append('<h3 class="im-group">Published</h3>\n<div class="table-scroll" tabindex="0" role="region" aria-label="Published Indic Minds episodes"><table>\n'
                   '<caption class="skip-link">Published Indic Minds episodes</caption>\n<thead><tr><th scope="col">Episode</th><th scope="col">Title</th>'
                   '<th scope="col">Primary source(s)</th><th scope="col">Video</th></tr></thead>\n<tbody>\n' + "\n".join(rows) + '\n</tbody></table></div>')
    if plan:
        items = "\n".join(f'<li><span class="im-num">{x["number"]}</span><span>{title(x)}<span class="im-src">Sources: {e(x["sources"].lower() if x["sources"] == "To be confirmed" else x["sources"])}</span></span></li>' for x in plan)
        out.append(f'<h3 class="im-group">Planned</h3>\n<p class="im-note">Not yet recorded.</p>\n<ol class="im-planned">\n{items}\n</ol>')
    out.append('</div>')
    return "\n".join(out)


RESEARCH_TYPES = [("publication", "Publications"), ("working-paper", "Working papers"), ("manuscript", "Manuscripts in preparation"),
                  ("presentation", "Conference presentations"), ("invited-lecture", "Invited lectures"), ("project", "Long-term projects")]
RESEARCH_STATUS = {"published": "Published", "under-review": "Under review", "working-paper": "Working paper",
                   "in-progress": "In progress", "presented": "Presented", "planned": "Planned"}


def research_records(rs, current):
    """research.html: the approved records by type, or the existing notice while there are none."""
    recs = rs["records"]
    if not recs:
        return current.strip()
    out = ['<section class="section" aria-labelledby="research-areas"><div class="container">',
           '<h2 class="section-title" id="research-areas">Research areas</h2>', '<div class="area-grid">']
    out += [f'<article class="area-card"><h3>{e(a)}</h3></article>' for a in rs["areas"]]
    out.append('</div></div></section>')
    for key, label in RESEARCH_TYPES:
        group = sorted([r for r in recs if r["type"] == key], key=lambda r: r.get("date", ""), reverse=True)
        if not group:
            continue
        out.append(f'<section class="section"><div class="container"><h2 class="section-title">{label}</h2><ul class="latest-list research-list">')
        for r in group:
            title = f'<a href="{r["link"]}">{e(r["title"])}</a>' if r.get("link") else f'<span class="rtitle">{e(r["title"])}</span>'
            meta = " · ".join(x for x in [e(r.get("venue", "")), e(r.get("date", ""))] if x)
            cite = f'<span class="what">{e(r["citation"])}</span>' if r.get("citation") and r["status"] == "published" else ""
            out.append(f'<li><span class="when">{RESEARCH_STATUS[r["status"]]}</span>{title}'
                       f'<span class="what">{meta}{" · " if meta and r.get("summary") else ""}{e(r.get("summary", ""))}</span>{cite}</li>')
        out.append('</ul></div></section>')
    out.append('<section class="section"><div class="container reading"><p class="verse-note">Status is shown for every item. '
               'This website is a companion to scholarly publication, not a substitute for peer review.</p></div></section>')
    return "\n".join(out)


# ---------------------------------------------------------------- regions
def fill(text, name, content, page):
    pat = re.compile(rf'(<!-- BUILD:{name} -->)(.*?)(<!-- /BUILD -->)', re.S)
    if not pat.search(text):
        raise SystemExit(f"{page}: region BUILD:{name} not found")
    return pat.sub(lambda m: m.group(1) + "\n" + content + "\n" + m.group(3), text, count=1)


# ---------------------------------------------------------------- checks
def page_text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def strip(h):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", h))).strip()


def same(a, b):
    """Compare titles, ignoring curly versus straight quotes."""
    t = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"'})
    return a.translate(t) == b.translate(t)


def checks(eps, courses):
    issues = []
    seen = set()
    for ep in eps:
        n = ep["number"]
        if n in seen:
            issues.append(f"Episode {n}: two records share this number.")
        seen.add(n)
        p = ROOT / ep["page"]
        if not p.exists():
            issues.append(f"Episode {n}: page {ep['page']} is missing.")
            continue
        s = page_text(ep["page"])
        h1 = strip(re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S).group(1))
        title = strip(re.search(r"<title>(.*?)</title>", s, re.S).group(1))
        if not same(h1, ep["title"]):
            issues.append(f"Episode {n}: the Episode Index title “{ep['title']}” differs from the page heading “{h1}”.")
        if not any(same(x, y) for x in (ep["title"], h1) for y in [title] + [title[i:i + len(x)] for i in range(len(title))]):
            issues.append(f"Episode {n}: the browser title “{title}” matches neither the record title nor the page heading.")
        if ep["video"] not in s:
            issues.append(f"Episode {n}: the page does not link the recorded video ({ep['video']}).")
    # other pages that name an episode title
    for page in ("concept-index.html", "verse-index.html", "sanskrit-terms.html", "sanskrit-grammar.html"):
        s = page_text(page)
        for m in re.finditer(r'href="(episode-\d\d\.html)"[^>]*>([^<]{12,})<', s):
            ep = next((x for x in eps if x["page"] == m.group(1)), None)
            label = strip(m.group(2))
            if ep and "companion" not in label.lower() and not label.startswith("Episode") and label not in (ep["title"],):
                issues.append(f"{page}: links {m.group(1)} as “{label}”, not the record title “{ep['title']}”.")
    # Corrections Log dates before the corrected episode's video date
    s = page_text("corrections.html")
    for tr in re.findall(r"<tr>.*?</tr>", s, re.S):
        d = re.search(r'data-sort="(\d{4}-\d\d(?:-\d\d)?)"', tr)
        m = re.search(r">Episode (\d+)<", tr)
        if d and m:
            ep = next((x for x in eps if x["number"] == int(m.group(1))), None)
            if ep and d.group(1) < ep["published"][:len(d.group(1))]:
                issues.append(f"Corrections Log: an entry dated {d.group(1)} corrects Episode {ep['number']}, published {ep['published']}.")
    for r in load("research.json")["records"]:
        if r.get("status") not in RESEARCH_STATUS or r.get("type") not in dict(RESEARCH_TYPES):
            issues.append(f"Research {r.get('id')}: unknown type or status.")
        if r.get("status") != "published" and r.get("citation"):
            issues.append(f"Research {r.get('id')}: has a citation but is not marked published.")
    for c in courses:
        if c["status"] not in ("registration-open", "confirmed", "accepted-dates-pending", "completed", "archived"):
            issues.append(f"Course {c['id']}: unknown status “{c['status']}”.")
    # de-duplicate, keep order
    return list(dict.fromkeys(issues))


def main():
    check_only = "--check" in sys.argv
    eps = load("episodes.json")["episodes"]
    courses = load("courses.json")["courses"]
    corrections = load("corrections.json")["corrections"]
    im = load("indic-minds.json")
    rs = load("research.json")
    cur = re.search(r"<!-- BUILD:research-records -->(.*?)<!-- /BUILD -->", (ROOT / "research.html").read_text(encoding="utf-8"), re.S).group(1)
    today = dt.date.today()
    targets = {
        "episodes.html": [("episode-count", episode_count(eps)), ("canto-cards", canto_cards(eps)),
                          ("canto-list", canto_list(eps)), ("episode-rows", episode_rows(eps))],
        "index.html": [("latest-episode", latest_episode(eps)), ("latest-scholarship", latest_scholarship(eps)),
                       ("upcoming-teaching", upcoming_teaching(courses, today))],
        "corrections.html": [("corrections-rows", corrections_rows(corrections))],
        "research.html": [("research-records", research_records(rs, cur))],
        "indic-minds.html": [("indic-minds-status", indic_minds_status(im)), ("indic-minds-episodes", indic_minds_episodes(im))],
        "teaching-learning.html": [("course-jump", course_jump(courses))] + [(f"course-status-{c['id']}", course_status(c)) for c in courses],
    }
    for slug in ("uvic", "uri-olli", "tufts-olli"):
        targets["teaching-learning.html"].append((f"materials-{slug}", course_materials(slug)))
    for ep in eps:
        targets[ep["page"]] = [("episode-facts", episode_facts(ep, eps, corrections)), ("episode-nav", episode_nav(ep, eps))]
    stale = []
    for page, regions in targets.items():
        path = ROOT / page
        old = path.read_text(encoding="utf-8")
        new = old
        for name, content in regions:
            new = fill(new, name, content, page)
        if new != old:
            stale.append(page)
            if not check_only:
                path.write_text(new, encoding="utf-8")
    issues = checks(eps, courses)
    report = ["# Content conflicts", "",
              "Generated by `scripts/build_content.py`. Each line is a place where the records and the pages disagree. "
              "Nothing here is corrected automatically; the author decides which version is right, then the record or the page is edited.", ""]
    report += [f"- {i}" for i in issues] or ["- None found."]
    if not check_only:
        (ROOT / "docs").mkdir(exist_ok=True)
        (ROOT / "docs" / "content-conflicts.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(("out of date: " + ", ".join(stale)) if stale and check_only else (f"built: {', '.join(stale) or 'no changes'}"))
    print(f"{len(issues)} conflict(s) for review" + (" (see docs/content-conflicts.md)" if issues and not check_only else ""))
    for i in issues:
        print("  -", i)
    if check_only and stale:
        sys.exit(1)


if __name__ == "__main__":
    main()
