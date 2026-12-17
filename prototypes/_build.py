#!/usr/bin/env python3
"""Builds the SI-UX-1 prototype pages from one shared template.
Prototype only: these pages are not linked from the live site, are marked noindex,
and are outside sitemap.xml and the search index. Content is taken from existing
pages of the site; anything not yet confirmed by the author is labelled as such."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
YT = "https://www.youtube.com/@Sattva-Intelligence"

NAV = [
    ("home", "Home", "index.html", None),
    ("research", "Research", None, [
        ("label", "Research"),
        ("Research overview", "research.html"),
        ("Research statement (PDF)", "../research-statement.pdf"),
    ]),
    ("texts", "Textual Studies", None, [
        ("label", "Bhāgavata Purāṇa"),
        ("Series and Episode Index", "../episodes.html"),
        ("Verse Index", "../verse-index.html"),
        ("Concept Index", "../concept-index.html"),
        ("Sanskrit Terms", "../sanskrit-terms.html"),
        ("Sanskrit Text & Grammar", "../sanskrit-grammar.html"),
        ("hr", ""),
        ("Method and Sources", "../method.html"),
        ("Corrections Log", "../corrections.html"),
    ]),
    ("teaching", "Teaching & Learning", None, [
        ("Course directory", "teaching.html"),
        ("Study pathways", "teaching.html#pathways"),
        ("Bhagavad Gītā Ślokas app", "../bhagavad-gita-slokas/"),
    ]),
    ("public", "Public Scholarship", None, [
        ("Indic Minds", "../indic-minds.html"),
        ("Indic Wisdom", "../indic-wisdom.html"),
        ("YouTube channel", YT),
        ("hr", ""),
        ("label", "Other initiatives"),
        ("Jyotiṣa projects", "../indic-wisdom.html#jyotisa"),
    ]),
    ("about", "About", "../about.html", None),
]

ICON_SEARCH = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>'
ICON_MOON = '<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
ICON_SUN = '<svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg>'
ICON_MENU = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


def nav(current):
    out = ['<nav class="primary-nav" id="primary-nav" aria-label="Main"><ul>']
    for key, label, href, items in NAV:
        cur = key == current
        if items is None:
            out.append(f'<li><a href="{href}"{" aria-current=\"page\"" if cur else ""}>{label}</a></li>')
            continue
        mid = f"menu-{key}"
        out.append(f'<li class="has-menu{" is-current" if cur else ""}"><button class="nav-top" type="button" aria-expanded="false" aria-controls="{mid}">{label}</button><ul class="menu" id="{mid}">')
        for a, b in items:
            if a == "label":
                out.append(f'<li class="menu-label" role="presentation">{b}</li>')
            elif a == "hr":
                out.append('<li role="presentation"><hr></li>')
            else:
                out.append(f'<li><a href="{b}">{a}</a></li>')
        out.append("</ul></li>")
    out.append("</ul></nav>")
    return "".join(out)


def page(fname, title, current, body, desc=""):
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title} — Sattva Intelligence (prototype)</title>
<meta name="description" content="{desc}">
<script>try{{if(localStorage.getItem("si-ds-theme")==="dark")document.documentElement.dataset.theme="dark"}}catch(e){{}}</script>
<link rel="preload" href="../fonts/source-serif-4-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="../images/app-icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="si-ds.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<aside class="proto-note" aria-label="Prototype notice">Design prototype for review (SI-UX-1). Not linked from the live site. Links marked with ../ open the current live pages.</aside>
<header class="site-header">
<div class="wrap nav-bar">
<a class="brand" href="index.html"><span class="brand-mark" aria-hidden="true">SI</span><span>Sattva Intelligence<small>Classical Indic Thought and Human Judgment</small></span></a>
{nav(current)}
<div class="header-tools">
<a class="icon-btn" href="../search.html" aria-label="Search the archive">{ICON_SEARCH}<span class="label">Search</span></a>
<button class="icon-btn" type="button" data-theme-toggle aria-pressed="false" aria-label="Switch to dark mode">{ICON_MOON}{ICON_SUN}</button>
<button class="icon-btn menu-toggle" type="button" aria-expanded="false" aria-controls="primary-nav">{ICON_MENU}<span>Menu</span></button>
</div>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
<div class="wrap">
<div class="cols">
<div><h2>Sattva Intelligence</h2><p>Close readings of classical Indic texts in conversation with research in philosophy, ethics, communication, and human judgment. An independent project by Lok Pokhrel.</p></div>
<div><h2>Textual Studies</h2><ul><li><a href="../episodes.html">Episode Index</a></li><li><a href="../verse-index.html">Verse Index</a></li><li><a href="../concept-index.html">Concept Index</a></li><li><a href="../sanskrit-terms.html">Sanskrit Terms</a></li><li><a href="../sanskrit-grammar.html">Sanskrit Text &amp; Grammar</a></li></ul></div>
<div><h2>Learning and Public</h2><ul><li><a href="teaching.html">Teaching &amp; Learning</a></li><li><a href="../indic-minds.html">Indic Minds</a></li><li><a href="../indic-wisdom.html">Indic Wisdom</a></li><li><a href="{YT}">YouTube</a></li></ul></div>
<div><h2>The Project</h2><ul><li><a href="../method.html">Method and Sources</a></li><li><a href="../corrections.html">Corrections Log</a></li><li><a href="../copyright.html">Copyright and Use</a></li><li><a href="../about.html">About</a></li></ul></div>
</div>
<p class="legal">© 2026 Lok Pokhrel / Sattva Intelligence. Sattva Intelligence is an independent project and does not represent any university or institution named on this site.</p>
</div>
</footer>
<script src="si-ds.js" defer></script>
</body>
</html>
'''
    (HERE / fname).write_text(html, encoding="utf-8")


PLATE_BHAG = '''<figure class="plate"><div class="frame"><img src="img/bhagavata-sridhara-1200.jpg" srcset="img/bhagavata-sridhara-640.jpg 640w, img/bhagavata-sridhara-900.jpg 900w, img/bhagavata-sridhara-1200.jpg 1200w" sizes="(max-width:820px) 100vw, 45vw" width="1200" height="1056" alt="Two folios of a Sanskrit manuscript in Devanāgarī, the Bhāgavata Purāṇa with Śrīdharasvāmin's commentary, with red ruled margins"{lazy}></div><figcaption>Bhāgavata Purāṇa with Śrīdharasvāmin's <i>Bhāvārthadīpikā</i>. University of Pennsylvania, Kislak Center, Ms. Coll. 390, Item 2383. Public domain.</figcaption></figure>'''

PLATE_NYAYA = '''<figure class="plate"><div class="frame"><img src="img/siddhantamanjari-1200.jpg" srcset="img/siddhantamanjari-640.jpg 640w, img/siddhantamanjari-900.jpg 900w, img/siddhantamanjari-1200.jpg 1200w" sizes="(max-width:820px) 100vw, 45vw" width="1200" height="424" alt="A long palm-leaf-format Sanskrit manuscript folio in Devanāgarī script"></div><figcaption>Jānakīnātha Bhaṭṭācārya, <i>Siddhāntamañjarī</i> (Śabdapariccheda). University of Pennsylvania, Kislak Center, Ms. Coll. 390, Item 2106. Public domain.</figcaption></figure>'''

# ---------------------------------------------------------------- content records
# A small sample of the structured registry proposed in SI-UX-8. On the real site
# these would live in content/*.json and drive the homepage, indexes and search.
COURSES = [
    dict(id="uvic-2027", inst="University of Victoria", unit="Continuing Studies", title="Attention, Action, and the Good Life: Classical Indic Thought",
         status=["open", "upcoming"], status_label=("status-open", "Registration open"),
         when="Begins Thursday, March 4, 2027", fmt="Online", texts="Bhagavad Gītā, Yoga Sūtra, Bhāgavata Purāṇa",
         note="For everyone. No background in philosophy or Sanskrit needed.",
         link=("Register at UVic", "https://continuingstudies.uvic.ca/humanities-social-sciences-and-law/courses/attention-action-and-the-good-life-classical-indic-thought"),
         detail="../teaching-learning.html#uvic-course"),
    dict(id="tufts-2027", inst="Tufts University", unit="Osher Lifelong Learning Institute (OLLI)", title="The Art of Living Well: Wisdom from Classical Indian Philosophy",
         status=["confirmed", "upcoming"], status_label=("status-confirmed", "Confirmed"),
         when="Mondays, 1:30–3:30 p.m. Eastern, from March 22, 2027", fmt="Online on Zoom, six sessions", texts="Bhagavad Gītā, Yoga Sūtra, Bhāgavata Purāṇa",
         note="Approved by Tufts OLLI. Registration is planned for February 1 to March 14, 2027; the official course link will be added when available.",
         link=None, detail="../teaching-learning.html#tufts-olli"),
    dict(id="uri-2027", inst="University of Rhode Island", unit="Osher Lifelong Learning Institute (OLLI)", title="The Art of Living Well: Wisdom from Classical Indian Philosophy",
         status=["tbc", "upcoming"], status_label=("status-tbc", "Accepted · dates to come"),
         when="Spring 2027", fmt="Online, four sessions", texts="Bhagavad Gītā, Yoga Sūtra, Bhāgavata Purāṇa",
         note="Accepted. Dates and registration will be posted when confirmed by URI OLLI.",
         link=None, detail="../teaching-learning.html#uri-olli"),
    dict(id="ochs-2026", inst="Oxford Centre for Hindu Studies", unit="Online teaching demonstration", title="Human Discernment in the Age of AI",
         status=["completed"], status_label=("status-completed", "Completed"),
         when="15 November 2026", fmt="Online", texts="Sāṃkhya Kārikā 20, 23; Yoga Sūtra 2.5, 2.26; Bhagavad Gītā 2.7, 18.63, 18.73",
         note="The recording is kept in a private academic archive and is not publicly available.",
         link=None, detail="../teaching-learning.html#selected-teaching-engagements"),
]

LATEST = [
    ("Video · Oct 27, 2026", "Episode 13 · Canto 3, Chapters 5–7", "../episode-13.html", "Vidura comes to Maitreya asking why the human pursuit of happiness can lead to further suffering.", ("status-published", "Published")),
    ("Research companion", "After Doubt Is Resolved: Vidura, Maitreya, and Continuing Inquiry", "../episode-13-research.html", "A scholarly working study of Bhāgavata Purāṇa 3.7.15–20. Not peer reviewed.", ("status-review", "Working study")),
    ("Teaching · Nov 15, 2026", "Human Discernment in the Age of AI", "../teaching-learning.html#selected-teaching-engagements", "Online teaching demonstration, Oxford Centre for Hindu Studies.", ("status-completed", "Completed")),
    ("Essay and video", "Why Achievement Is Not Enough", "../indic-wisdom-01.html", "Indic Wisdom companion to Episode 7, on achievement, adaptation, and flourishing.", ("status-published", "Published")),
]


def latest_records():
    out = []
    for when, title, href, summary, st in LATEST:
        out.append(f'<article class="record"><div class="when">{when}</div><div><h3><a href="{href}">{title}</a></h3><p>{summary}</p></div><span class="status {st[0]}">{st[1]}</span></article>')
    return "\n".join(out)


def course_cards(only_upcoming=False):
    out = []
    for c in COURSES:
        if only_upcoming and "upcoming" not in c["status"]:
            continue
        link = f'<a class="btn btn-primary" href="{c["link"][1]}">{c["link"][0]}</a>' if c["link"] else ""
        out.append(f'''<article class="course" data-status="{' '.join(c['status'])}" id="{c['id']}">
<div><p class="inst">{c['inst']}</p><p class="meta">{c['unit']}</p><span class="status {c['status_label'][0]}">{c['status_label'][1]}</span></div>
<div><h3>{c['title']}</h3><p>{c['note']}</p><div class="actions" style="margin-top:0">{link}<a class="text-link" href="{c['detail']}">Course details</a></div></div>
<dl><dt>When</dt><dd>{c['when']}</dd><dt>Format</dt><dd>{c['fmt']}</dd><dt>Texts</dt><dd>{c['texts']}</dd></dl>
</article>''')
    return "\n".join(out)


# ---------------------------------------------------------------- HOME
home = f'''
<section class="hero">
<div class="wrap">
<div>
<p class="eyebrow">Independent scholarship</p>
<h1>Sattva Intelligence</h1>
<p class="tagline">Classical Indic Thought and Human Judgment</p>
<p>Sattva Intelligence brings close readings of classical Indic texts into conversation with original research in philosophy, ethics, communication, and human judgment. The project studies philosophical, theological, and devotional arguments in their textual contexts, without requiring readers to share particular religious commitments. Sources, interpretations, uncertainties, and corrections are identified openly.</p>
<div class="actions"><a class="btn btn-primary" href="../episodes.html">Browse the Bhāgavata archive</a><a class="btn" href="teaching.html">Teaching &amp; Learning</a><a class="btn" href="{YT}">YouTube channel</a></div>
</div>
{PLATE_BHAG.format(lazy=' fetchpriority="high"')}
</div>
</section>

<section class="section">
<div class="wrap">
<p class="eyebrow">The project</p>
<h2>Four areas of work</h2>
<div class="grid grid-4" style="margin-top:var(--s5)">
<article class="area"><h3>Research and publications</h3><p>Research in Indic philosophy, communication ethics, and responsible technological delegation. Work is identified by its actual status.</p><ul><li><span class="status status-progress">Record in preparation</span></li></ul><a class="text-link" href="research.html">Research overview</a></article>
<article class="area"><h3>Textual studies</h3><p>A chapter-by-chapter reading of the Bhāgavata Purāṇa: 13 episodes so far, across Cantos 1 to 3, with companion pages.</p><ul><li><a href="../episodes.html">Episode Index</a></li><li><a href="../verse-index.html">Verse Index</a> · <a href="../concept-index.html">Concept Index</a></li><li><a href="../sanskrit-terms.html">Sanskrit Terms</a> · <a href="../sanskrit-grammar.html">Text &amp; Grammar</a></li></ul><a class="text-link" href="episode-13.html">Latest episode</a></article>
<article class="area"><h3>Teaching and learning</h3><p>Courses on classical Indic thought for universities and lifelong learners, with open study pathways for independent readers.</p><ul><li>Three courses in spring 2027</li><li><a href="../bhagavad-gita-slokas/">Bhagavad Gītā Ślokas</a> app</li></ul><a class="text-link" href="teaching.html">Course directory</a></article>
<article class="area"><h3>Public scholarship</h3><p>Series and essays that carry classical arguments to a wider audience while keeping doctrine and application distinct.</p><ul><li><a href="../indic-minds.html">Indic Minds</a>: Season One, Nyāya</li><li><a href="../indic-wisdom.html">Indic Wisdom</a>: essays and videos</li></ul><a class="text-link" href="{YT}">YouTube channel</a></article>
</div>
</div>
</section>

<section class="section">
<div class="wrap with-aside">
<div>
<p class="eyebrow">Recently added</p>
<h2>Latest scholarship</h2>
<p class="meta">Generated from the content records, so a new episode or essay appears here without editing this page by hand.</p>
{latest_records()}
</div>
<aside aria-labelledby="upcoming-h">
<p class="eyebrow">Teaching</p>
<h2 id="upcoming-h" style="font-size:var(--fs-lg)">Upcoming</h2>
<ul style="list-style:none;padding:0;margin:0;font:400 var(--fs-sm)/1.45 var(--sans)">
<li style="padding:var(--s3) 0;border-top:1px solid var(--line)"><strong>University of Victoria</strong><br>Attention, Action, and the Good Life<br><span class="meta">From March 4, 2027 · Online</span></li>
<li style="padding:var(--s3) 0;border-top:1px solid var(--line)"><strong>Tufts University, OLLI</strong><br>The Art of Living Well<br><span class="meta">From March 22, 2027 · Online</span></li>
<li style="padding:var(--s3) 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><strong>University of Rhode Island, OLLI</strong><br>The Art of Living Well<br><span class="meta">Spring 2027 · dates to come</span></li>
</ul>
<p style="margin-top:var(--s4)"><a class="text-link" href="teaching.html">All teaching</a></p>
</aside>
</div>
</section>

<section class="section">
<div class="wrap">
<p class="eyebrow">How the archive is kept</p>
<h2>Read alongside the series</h2>
<p class="reading meta">The site records what each episode covers, which sources were used, and how errors are corrected.</p>
<div class="commitments" style="margin-top:var(--s5)">
<div><p class="n">01</p><h3>Method and Sources</h3><p class="meta">The source hierarchy and the line between translation and interpretation.</p><a class="text-link" href="../method.html">Read the method</a></div>
<div><p class="n">02</p><h3>Corrections Log</h3><p class="meta">A public record of substantive corrections to published episodes.</p><a class="text-link" href="../corrections.html">View corrections</a></div>
<div><p class="n">03</p><h3>Copyright and Use</h3><p class="meta">How the texts, images, and companion pages may be cited and reused.</p><a class="text-link" href="../copyright.html">Read the terms</a></div>
</div>
</div>
</section>

<section class="section">
<div class="wrap reading">
<p class="eyebrow">About the author</p>
<p>Lok Pokhrel is a Visiting Research Associate in the Department of Religion at Rutgers University, and a communication scholar based in Vancouver.</p>
<a class="text-link" href="../about.html">About Lok Pokhrel</a>
</div>
</section>
'''
page("index.html", "Home", "home", home, "Prototype homepage for Sattva Intelligence.")

# ---------------------------------------------------------------- RESEARCH
research = f'''
<section class="page-head"><div class="wrap">
<div><p class="breadcrumb"><a href="index.html">Home</a> › Research</p><p class="eyebrow">Research</p><h1>Research and Publications</h1>
<p class="lede">Research in Indic philosophy, communication ethics, and responsible technological delegation. This website is a companion to scholarly publication, not a substitute for peer review.</p></div>
{PLATE_NYAYA}
</div></section>

<section class="section"><div class="wrap">
<div class="panel-quiet" style="margin-bottom:var(--s6)"><p style="margin:0"><span class="status status-progress">Prototype layout</span>&nbsp; This page shows the structure only. Records below use the two lines of inquiry already described on the About page. Every title, status, and abstract will be filled in from records you approve, and nothing confidential is published.</p></div>
<h2 class="eyebrow">Research areas</h2>
<div class="grid grid-4">
<div class="area"><h3>Classical Indic philosophy and moral psychology</h3></div>
<div class="area"><h3>Communication theory and media ethics</h3></div>
<div class="area"><h3>Human judgment and responsible AI delegation</h3></div>
<div class="area"><h3>Comparative philosophical inquiry</h3></div>
</div>
</div></section>

<section class="section"><div class="wrap with-aside">
<div>
<h2>Records by type</h2>
<p class="meta">Each record carries one status: Published, Under review, Working paper, In progress, or Presented. Nothing unpublished is shown as published.</p>

<h3 style="margin-top:var(--s6)">Long-term projects</h3>
<article class="record"><div class="when">Project</div><div><h3><a href="#template">Advaita and Spanda Communication Model (ASCM)</a></h3><p>Examines recognition and meaningful exchange in digital communication, with an exploratory application to public discourse on artificial intelligence and higher education.</p></div><span class="status status-progress">In progress</span></article>
<article class="record"><div class="when">Project</div><div><h3><a href="#template">Sattva-Based Cognitive Alignment Theory</a></h3><p>Examines the conditions under which a person's capacity for evaluation and judgment is actually exercised.</p></div><span class="status status-progress">In progress</span></article>

<h3 style="margin-top:var(--s6)">Invited lectures and teaching demonstrations</h3>
<article class="record"><div class="when">Nov 15, 2026</div><div><h3><a href="teaching.html#ochs-2026">Human Discernment in the Age of AI</a></h3><p>Oxford Centre for Hindu Studies, online teaching demonstration.</p></div><span class="status status-completed">Presented</span></article>

<h3 style="margin-top:var(--s6)">Publications · Working papers · Conference presentations</h3>
<article class="record"><div class="when">—</div><div><h3>[Records to be supplied by the author]</h3><p>Citation, venue, and status come from the approved record. Peer-reviewed status is shown only when it applies.</p></div><span class="status status-tbc">Awaiting records</span></article>
</div>
<aside class="source-panel" id="template">
<h3>Research project template</h3>
<dl style="margin:0;font:400 var(--fs-sm)/1.5 var(--sans)">
<dt><strong>Title</strong></dt><dd style="margin:0 0 8px">As approved</dd>
<dt><strong>Status</strong></dt><dd style="margin:0 0 8px">One label, with date</dd>
<dt><strong>Abstract</strong></dt><dd style="margin:0 0 8px">150 to 250 words</dd>
<dt><strong>Research questions</strong></dt><dd style="margin:0 0 8px">Numbered list</dd>
<dt><strong>Methodology</strong></dt><dd style="margin:0 0 8px">Texts, editions, methods</dd>
<dt><strong>References</strong></dt><dd style="margin:0 0 8px">Verified citations only</dd>
<dt><strong>Related scholarship</strong></dt><dd style="margin:0">Links to episodes, essays, courses</dd>
</dl>
</aside>
</div></section>
'''
page("research.html", "Research", "research", research, "Prototype research overview.")

# ---------------------------------------------------------------- EPISODE 13
chapters = [("0:00", 0, "Vidura’s question about happiness"), ("8:11", 491, "Before the world was manifested"), ("19:50", 1190, "The principles and the deities’ problem"),
            ("33:38", 2018, "The Lord enters, and the threefold structure"), ("45:03", 2703, "The faculties and the worlds of the universal body"),
            ("54:32", 3272, "The social orders and the limits of description"), ("1:03:00", 3780, "Why would a complete being act?"),
            ("1:13:00", 4380, "Maya, the dream and the moon in water"), ("1:24:00", 5040, "Vidura’s acceptance and the larger questions"),
            ("1:33:00", 5580, "The gift of fearlessness"), ("1:40:00", 6000, "Maitreya’s joy and the next inquiry")]
chap_html = "".join(f'<li><a href="https://youtu.be/-dUTYpG66po?t={s}">{t}</a><span>{d}</span></li>' for t, s, d in chapters)
terms = [("Māyā", "माया", "mā-yā", "The Lord’s power of manifestation and, in Chapter 7, the setting of apparent bondage."),
         ("Kāla", "काल", "kā-la", "Time as an ordering factor in manifestation."),
         ("Mahat", "महत्", "ma-hat", "The great principle in the cosmological sequence."),
         ("Ahaṃkāra", "अहंकार", "a-haṃ-kā-ra", "The differentiating ‘I’-principle, not simply personal arrogance."),
         ("Guṇas", "गुण", "gu-ṇa", "Sattva, rajas and tamas, the three modes of material nature."),
         ("Virāṭ Puruṣa", "विराट् पुरुष", "vi-rāṭ pu-ru-ṣa", "The universal person through whose body cosmic functions are described."),
         ("Līlā", "लीला", "lī-lā", "Divine play, raised as a philosophical question rather than a sufficient explanation by itself."),
         ("Jīvābhayapradāna", "जीवाभयप्रदान", "", "Giving fearlessness to living beings (3.7.41).")]
term_html = "".join(f'<div><dt>{a} <span class="deva" lang="sa">{b}</span></dt><dd>{(c + ". ") if c else ""}{d}</dd></div>' for a, b, c, d in terms)
notes = [("1. Vidura’s Question and the Beginning of Creation (3.5)", "Vidura asks why actions undertaken for happiness so often fail to relieve suffering. Maitreya’s answer turns toward Bhagavān before manifestation, the emergence of māyā, kāla, mahat and ahaṃkāra, and the differentiation of the guṇas, faculties and elements."),
         ("2. Why the Deities Cannot Act Separately (3.5.38–51)", "The presiding deities possess distinct capacities yet cannot accomplish their work independently. Their prayer places the order of creation within dependence upon Bhagavān and reconnects cosmology to suffering, refuge and devotion."),
         ("3. The Virāṭ Puruṣa and Threefold Experience (3.6)", "The Lord’s entry activates the principles of manifestation. The universal person provides a framework for the senses, their presiding deities and their objects. The distinctions adhyātma, adhidaiva and adhibhūta are especially important."),
         ("4. The Cosmic Body, Society and the Limits of Description (3.6)", "The chapter relates cosmic regions and four varṇas to the universal body. Its religious ordering and the precedence assigned to the brāhmaṇa require careful historical interpretation. Maitreya also acknowledges the limits of speech and mind in describing Bhagavān."),
         ("5. Divine Action, Māyā and Bondage (3.7.2–11)", "Vidura asks how qualities and actions, even as līlā, can belong to the unchanging, nirguṇa Lord. He presses the related problem of how a living being can experience bondage and suffering. Maitreya responds with analogies of dream and reflection."),
         ("6. Devotion, Resolution of Doubts and Fearlessness (3.7.12–41)", "Maitreya describes a gradual loosening of misconception through devotional discipline, grace and hearing of the Lord’s qualities. Vidura acknowledges the resolution of his doubts, continues asking about the world and religious duties, and closes by praising the gift of fearlessness to living beings.")]
notes_html = "".join(f"<h3>{h}</h3><p>{p}</p>" for h, p in notes)
ep = f'''
<section class="page-head"><div class="wrap" style="grid-template-columns:1fr">
<div>
<p class="breadcrumb"><a href="index.html">Home</a> › <a href="../episodes.html">Textual Studies</a> › Bhāgavata Purāṇa › Canto 3 › Episode 13</p>
<p class="eyebrow">Bhāgavata Purāṇa · Episode 13</p>
<h1>Why Do We Suffer? Vidura’s Questions on Creation and Consciousness</h1>
<p class="lede">Vidura and Maitreya on manifestation, māyā, consciousness, and bondage.</p>
<p class="meta" style="margin-top:var(--s3)"><span class="status status-review">Title to confirm</span>&nbsp; The Episode Index lists this episode as “Vidura’s Questions: Creation, Bondage, and Fearlessness”. One title will be used everywhere once you confirm it.</p>
<dl class="facts">
<div><dt>Episode</dt><dd>13 of 13 published</dd></div>
<div><dt>Text covered</dt><dd>Canto 3, Chapters 5–7</dd></div>
<div><dt>Published</dt><dd>October 27, 2026</dd></div>
<div><dt>Primary source</dt><dd>G. V. Tagare, trans. (Motilal Banarsidass)</dd></div>
<div><dt>Corrections</dt><dd>None recorded</dd></div>
</dl>
</div>
</div></section>

<div class="wrap with-aside section" style="border-top:0">
<article class="article reading" style="max-width:none">
<div class="video" data-id="-dUTYpG66po" data-title="Episode 13 on YouTube"><button type="button"><span class="play" aria-hidden="true"></span><span>Play Episode 13</span><small>The YouTube player loads only when you press play.</small></button></div>
<p class="kind-note"><a href="https://youtu.be/-dUTYpG66po">Open Episode 13 on YouTube</a> instead.</p>

<h2 id="overview">Episode overview</h2>
<p>Vidura comes to Maitreya asking why the human pursuit of happiness can lead to further suffering. The discussion moves through the origins of the manifested world, the emergence and coordination of its principles, the universal person, and the problem of bondage. The episode closes with Maitreya’s account of devotion and Vidura’s praise of spiritual fearlessness.</p>

<h2 id="text">Text covered</h2>
<p>Bhāgavata Purāṇa, Canto 3, Chapters 5–7. Chapter 5 introduces Vidura’s inquiry and the principles of creation. Chapter 6 presents the Virāṭ Puruṣa, the faculties and their presiding powers, cosmic and social order, and the limits of description. Chapter 7 addresses divine activity, māyā, apparent bondage, devotion, and the gift of fearlessness.</p>

<h2 id="chapters">Video chapters</h2>
<ol class="chapters">{chap_html}</ol>
<p class="kind-note">Chapter links reproduce the time markers supplied with the published episode description. Note on the social orders (54:32): this section examines the four varṇas as presented in the Bhāgavata Purāṇa, distinguishing the text’s theological account from historical interpretations and contemporary questions about hereditary caste.</p>

<h2 id="sources">Primary source and method</h2>
<div class="source-panel"><h3>Sources</h3><p>The primary text is the Bhāgavata Purāṇa, Canto 3, Chapters 5–7. G. V. Tagare’s English translation (Motilal Banarsidass) is a principal reference.</p><p style="margin:0">The episode distinguishes Sanskrit textual claims from interpretive comparisons and does not equate the Bhāgavata’s devotional cosmology with every other Sāṃkhya or Vedānta account.</p></div>

<h2 id="notes">Textual and philosophical notes</h2>
{notes_html}

<h2 id="passages">Sanskrit passages</h2>
<ul class="xref">
<li><a href="../sanskrit-grammar.html#bp-3-5-2">3.5.2 Vidura’s question</a></li><li><a href="../verse-index.html">3.5.23–24</a></li><li><a href="../verse-index.html">3.5.38–51</a></li><li><a href="../verse-index.html">3.6.9</a></li><li><a href="../verse-index.html">3.6.12–26</a></li><li><a href="../verse-index.html">3.6.27–40</a></li><li><a href="../verse-index.html">3.7.2</a></li><li><a href="../verse-index.html">3.7.9–14</a></li><li><a href="../verse-index.html">3.7.36</a></li><li><a href="../verse-index.html">3.7.41</a></li>
</ul>
<p class="kind-note">In the full build each reference opens its own verse record. The Sanskrit study prototype shows that record using 1.1.1, which has the fullest notes so far.</p>

<h2 id="terms">Related concepts and terms</h2>
<dl class="term-list">{term_html}</dl>

<h2 id="qualifications">Interpretive qualifications</h2>
<div class="interp"><p>This companion page is a guide to the episode, not a critical edition of the Sanskrit or a replacement for the text. Philosophical applications are presented as interpretations.</p><p style="margin:0"><strong>Discussion question.</strong> If the Lord is complete and unchanging, why does creation occur, and how should the suffering of living beings be understood? What changes when Vidura’s question about the world becomes a question about liberation?</p></div>

<h2 id="research">Extended research</h2>
<p>For a focused comparative study of Vidura’s resolved doubt, the remaining problem of apprehension, and devotional association in Bhāgavata Purāṇa 3.7.15–20, see the <a href="../episode-13-research.html">extended scholarly research companion</a>. The study distinguishes provisional interpretations from readings awaiting independent edition-level verification.</p>

<h2 id="cite">Citation</h2>
<div class="cite">Pokhrel, Lok. 2026. “Episode 13: Why Do We Suffer? Vidura’s Questions on Creation and Consciousness.” <i>Sattva Intelligence</i>. https://lokpokhrel11.github.io/Sattva-Intelligence.ai/episode-13.html.<br><span class="meta">The year follows the video publication date, not a separately verified webpage publication date.</span></div>

<h2 id="history">Revision and correction history</h2>
<table><thead><tr><th>Date</th><th>Change</th></tr></thead><tbody><tr><td>Oct 27, 2026</td><td>Video published; companion page released.</td></tr><tr><td>—</td><td>No corrections recorded in the <a href="../corrections.html">Corrections Log</a>.</td></tr></tbody></table>

<nav class="prev-next" aria-label="Episodes"><a href="../episode-12.html"><small>Previous · Episode 12</small>Vidura’s Journey and Krishna’s Final Days</a><span class="empty">Episode 14 not yet published</span></nav>
</article>
<aside class="toc" aria-labelledby="toc-h"><h2 id="toc-h">On this page</h2><ol>
<li><a href="#overview">Overview</a></li><li><a href="#text">Text covered</a></li><li><a href="#chapters">Video chapters</a></li><li><a href="#sources">Sources and method</a></li><li><a href="#notes">Notes</a></li><li><a href="#passages">Sanskrit passages</a></li><li><a href="#terms">Concepts and terms</a></li><li><a href="#qualifications">Qualifications</a></li><li><a href="#research">Extended research</a></li><li><a href="#cite">Citation</a></li><li><a href="#history">Revisions</a></li>
</ol></aside>
</div>
'''
page("episode-13.html", "Episode 13", "texts", ep, "Prototype episode page: Bhāgavata Purāṇa Episode 13, Canto 3, Chapters 5–7.")

# ---------------------------------------------------------------- VERSE 1.1.1
morph = [("janma-ādi", "Compound", "birth/origination and the rest"), ("asya", "Genitive singular pronoun", "of this"), ("yataḥ", "Relative adverb/pronominal form", "from whom/which; from where"),
         ("anvayāt", "Ablative singular", "through direct relation, connection, or presence"), ("itarataḥ", "Adverbial form", "otherwise; indirectly; from the other side"),
         ("artheṣu", "Locative plural masculine", "in matters, objects, or meanings"), ("abhijñaḥ", "Nominative singular masculine", "fully knowing; cognizant"),
         ("svarāṭ", "Nominative singular masculine", "independent; self-ruling"), ("tene", "Perfect, third person singular of √tan", "imparted; communicated"),
         ("hṛdā", "Instrumental singular neuter", "through/in the heart"), ("ādi-kavaye", "Dative singular masculine", "to the first sage or primordial poet"),
         ("muhyanti", "Present, third person plural", "they become confused or bewildered"), ("sūrayaḥ", "Nominative plural masculine", "sages; learned or discerning persons"),
         ("amṛṣā", "Predicative/adverbial form", "not false; real"), ("nirasta-kuhakam", "Compound", "from which deception/illusion is removed"),
         ("satyam param", "Accusative singular neuter", "the highest or ultimate reality/truth"), ("dhīmahi", "First person plural verbal form", "we contemplate; we meditate upon")]
morph_rows = "".join(f'<tr><td lang="sa-Latn">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in morph)
verse = f'''
<section class="page-head"><div class="wrap" style="grid-template-columns:1fr">
<div>
<p class="breadcrumb"><a href="index.html">Home</a> › <a href="../episodes.html">Textual Studies</a> › <a href="../verse-index.html">Verse Index</a> › 1.1.1</p>
<p class="eyebrow">Sanskrit study · Verse record</p>
<h1>Bhāgavata Purāṇa 1.1.1</h1>
<p class="lede">The opening invocation: cosmic origin, knowledge, transmitted understanding, and ultimate reality.</p>
<dl class="facts">
<div><dt>Record</dt><dd>bp-1-1-1</dd></div>
<div><dt>Metre</dt><dd>Not yet recorded</dd></div>
<div><dt>Discussed in</dt><dd><a href="../episode-06.html">Episode 6</a> (Canto 1, Chapters 1–3) · <a href="../episode-02.html">Episode 2</a> (cross-reference)</dd></div>
<div><dt>Edition</dt><dd>Text as given on the current Grammar page</dd></div>
</dl>
</div>
</div></section>

<div class="wrap section" style="border-top:0">
<div class="verse">
<div class="verse-head"><h2>Layers</h2>
<div class="layer-tabs" role="group" aria-label="Show or hide layers">
<button type="button" aria-pressed="true" aria-controls="l-deva">Devanāgarī</button><button type="button" aria-pressed="true" aria-controls="l-iast">IAST</button><button type="button" aria-pressed="true" aria-controls="l-pada">Padaccheda</button><button type="button" aria-pressed="true" aria-controls="l-morph">Morphology</button><button type="button" aria-pressed="true" aria-controls="l-lit">Literal rendering</button><button type="button" aria-pressed="true" aria-controls="l-notes">Grammatical notes</button><button type="button" aria-pressed="true" aria-controls="l-interp">Interpretation</button>
</div></div>
<div class="layer" id="l-deva"><div class="layer-label">Devanāgarī <button class="copy" type="button" data-copy="t-deva">Copy</button></div>
<p class="deva-verse" lang="sa" id="t-deva">जन्माद्यस्य यतोऽन्वयादितरतश्चार्थेष्वभिज्ञः स्वराट् ।
तेने ब्रह्म हृदा य आदिकवये मुह्यन्ति यत्सूरयः ।
तेजोवारिमृदां यथा विनिमयो यत्र त्रिसर्गोऽमृषा ।
धाम्ना स्वेन सदा निरस्तकुहकं सत्यं परं धीमहि ॥ १ ॥</p></div>
<div class="layer" id="l-iast"><div class="layer-label">IAST transliteration <button class="copy" type="button" data-copy="t-iast">Copy</button></div>
<p class="iast-verse" lang="sa-Latn" id="t-iast">janmādy asya yato 'nvayād itarataś cārtheṣv abhijñaḥ svarāṭ |
tene brahma hṛdā ya ādi-kavaye muhyanti yat sūrayaḥ |
tejo-vāri-mṛdāṁ yathā vinimayo yatra tri-sargo 'mṛṣā |
dhāmnā svena sadā nirasta-kuhakaṁ satyaṁ paraṁ dhīmahi || 1 ||</p></div>
<div class="layer" id="l-pada"><div class="layer-label">Padaccheda (word separation)</div><p class="meta" style="margin:0">Not yet prepared for this verse. The layer stays empty until a verified word separation is supplied; nothing is generated automatically.</p></div>
<div class="layer" id="l-morph"><div class="layer-label">Morphology · selected forms</div>
<div class="table-wrap" tabindex="0" role="region" aria-label="Selected forms of 1.1.1"><table class="morph"><thead><tr><th scope="col">Form</th><th scope="col">Analysis</th><th scope="col">Basic sense here</th></tr></thead><tbody>{morph_rows}</tbody></table></div>
<p class="kind-note">Grammatical analysis. A selection of forms, not a complete parsing.</p></div>
<div class="layer" id="l-lit"><div class="layer-label">Literal rendering</div><p class="meta" style="margin:0">Not yet prepared. When added, it stays close to the Sanskrit and is labelled as a working rendering, not a published translation.</p></div>
<div class="layer" id="l-notes"><div class="layer-label">Grammatical notes</div>
<h3>From origin to knowledge</h3>
<p>The opening <i lang="sa-Latn">janmādy asya yataḥ</i> establishes a relation between the world and that from which its origination and subsequent processes proceed. The verse then immediately introduces epistemic language through <i lang="sa-Latn">abhijñaḥ</i>, “fully knowing,” and <i lang="sa-Latn">svarāṭ</i>, “independent.”</p>
<p>Knowledge also enters through the relation between the source and the <i lang="sa-Latn">ādi-kavi</i>. The verbal form <i lang="sa-Latn">tene</i> presents knowledge as communicated, while <i lang="sa-Latn">muhyanti yat sūrayaḥ</i> introduces the possibility that even learned persons can be bewildered.</p>
<h3>The closing verb</h3>
<p style="margin:0">The verse culminates in <i lang="sa-Latn">satyaṁ paraṁ dhīmahi</i>. The object is <i lang="sa-Latn">satyaṁ param</i>, while <i lang="sa-Latn">dhīmahi</i> is first person plural: “we contemplate” or “we meditate upon.”</p></div>
<div class="layer" id="l-interp"><div class="layer-label">Interpretation</div>
<div class="interp"><p>The opening verse therefore does not merely make a series of propositions about ultimate reality. It concludes by positioning the speaker and audience in relation to that reality through an act of contemplation.</p>
<p style="margin:0">Several concerns appear together in a single compressed verse: cosmic origin, knowledge, independence, transmitted understanding, the possibility of error, appearance, and ultimate reality. The grammar helps prevent one element from being isolated as though it exhausted the verse.</p></div>
<p class="kind-note">Interpretive reading, kept separate from the grammatical analysis above.</p></div>
</div>

<div class="grid grid-2" style="margin-top:var(--s6)">
<div><h2 style="font-size:var(--fs-lg)">Connections</h2><ul class="xref"><li><a href="../episode-06.html">Episode 6</a></li><li><a href="../episode-02.html">Episode 2</a></li><li><a href="../concept-index.html">Concept Index</a></li><li><a href="../sanskrit-terms.html">Sanskrit Terms</a></li><li><a href="../sanskrit-grammar.html#bp-1-1-1">Current grammar entry</a></li></ul></div>
<div><h2 style="font-size:var(--fs-lg)">Source reference</h2><p class="meta">Edition and verse numbering will be named here for every record, so a reader can check the text against a printed edition.</p></div>
</div>
<nav class="prev-next" aria-label="Verses"><span class="empty" style="text-align:left">First verse of the text</span><a class="next" href="../sanskrit-grammar.html#bp-1-1-2"><small>Next verse</small>1.1.2</a></nav>
</div>
'''
page("verse-1-1-1.html", "Bhāgavata Purāṇa 1.1.1", "texts", verse, "Prototype Sanskrit verse record for Bhāgavata Purāṇa 1.1.1.")

# ---------------------------------------------------------------- TEACHING
teach = f'''
<section class="page-head"><div class="wrap" style="grid-template-columns:1fr">
<div><p class="breadcrumb"><a href="index.html">Home</a> › Teaching &amp; Learning</p><p class="eyebrow">Teaching &amp; Learning</p><h1>Course directory</h1>
<p class="lede">Courses on classical Indic thought for universities and lifelong learners, and open study pathways for independent readers.</p></div>
</div></section>

<section class="section"><div class="wrap">
<div class="filters" role="group" aria-label="Filter teaching engagements">
<button type="button" aria-pressed="true" data-filter="all">All</button><button type="button" aria-pressed="false" data-filter="upcoming">Upcoming</button><button type="button" aria-pressed="false" data-filter="open">Registration open</button><button type="button" aria-pressed="false" data-filter="confirmed">Confirmed</button><button type="button" aria-pressed="false" data-filter="completed">Completed</button>
</div>
<h2 class="visually-hidden">Teaching engagements</h2><p id="filter-status" class="visually-hidden" aria-live="polite"></p>
{course_cards()}
<p class="meta">Institution names identify where a course is taught. No institutional logos are used, and Sattva Intelligence is not an official website of any institution listed.</p>
</div></section>

<section class="section" id="pathways"><div class="wrap">
<p class="eyebrow">Open-access resources</p>
<h2>Study pathways</h2>
<p class="reading meta">Suggestions for instructors and independent readers, not complete or accredited courses.</p>
<div class="grid grid-2" style="margin-top:var(--s5)">
<article class="area"><h3>Bhagavad Gītā Ślokas <span class="deva" lang="sa" style="font-weight:400">भगवद्गीता श्लोकाः</span></h3><p>Memorize and chant 50 selected verses from chapters 2 to 18 with active recall, spaced repetition, and soft tanpura accompaniment.</p><a class="text-link" href="../bhagavad-gita-slokas/">Open application</a></article>
<article class="area"><h3>Bhāgavata Purāṇa: Narrative and Interpretation</h3><p>Follow the chapter-by-chapter video series and companion pages, and the interpretive questions they raise.</p><a class="text-link" href="../episodes.html">Browse episodes</a></article>
<article class="area"><h3>Reading Selected Sanskrit Passages</h3><p>Compare Devanāgarī and IAST readings, consult grammatical notes, and trace passages through the verse index.</p><a class="text-link" href="verse-1-1-1.html">Sanskrit study</a></article>
<article class="area"><h3>Reasoning and Contemporary Questions</h3><p>Introductory discussions of Nyāya and essays connecting classical traditions with present-day questions.</p><a class="text-link" href="../indic-minds.html">Indic Minds</a></article>
</div>
</div></section>
'''
page("teaching.html", "Teaching & Learning", "teaching", teach, "Prototype course directory.")

# ---------------------------------------------------------------- DESIGN SYSTEM
sw = [("Scholarly navy", "#17243F", "Header band, primary buttons"), ("Navy 700", "#1F2E4D", "Links, outlines"), ("Manuscript ivory", "#FAF6EC", "Page background"),
      ("Paper", "#FFFDF8", "Cards, tables"), ("Warm neutral", "#F3ECDD", "Page heads, quiet panels"), ("Neutral line", "#E7DCC6", "Rules and borders"),
      ("Reading ink", "#1B1E26", "Body text (15.9:1 on ivory)"), ("Ink soft", "#4B4A47", "Secondary text"), ("Antique gold 700", "#8A5D14", "Eyebrows, small labels (5.3:1)"),
      ("Antique gold 500", "#B8893A", "Rules and accents only, never text"), ("Gold 300", "#D8B878", "Accents on navy (8.1:1)"), ("Status green", "#2F5D46", "Published, completed")]
sw_html = "".join(f'<div class="swatch"><i style="background:{h}"></i><span><b>{n}</b>{h}<br>{u}</span></div>' for n, h, u in sw)
ds = f'''
<section class="page-head"><div class="wrap" style="grid-template-columns:1fr"><div>
<p class="eyebrow">SI-UX-1</p><h1>Design system</h1>
<p class="lede">Tokens and components for every page type. Reading mode (light) is shown; use the moon button to see dark mode.</p></div></div></section>

<section class="section"><div class="wrap">
<h2>Colour</h2><p class="meta">Scholarly navy, manuscript ivory, antique gold, reading ink, warm neutrals. All text pairs meet WCAG 2.2 AA (4.5:1) in both modes.</p>
<div class="swatches">{sw_html}</div>
</div></section>

<section class="section"><div class="wrap">
<h2>Type</h2><p class="meta">The three families the site already uses, now self-hosted: Source Serif 4 (reading and headings), Source Sans 3 (interface and data), Noto Serif Devanagari (Sanskrit). No new font families.</p>
<div class="specimen"><span class="meta">Display · 56 / 400</span><span style="font-size:var(--fs-2xl);line-height:1.1">Bhāgavata Purāṇa</span></div>
<div class="specimen"><span class="meta">Heading 2 · 36 / 400</span><span style="font-size:var(--fs-xl)">Textual and philosophical notes</span></div>
<div class="specimen"><span class="meta">Heading 3 · 20 / 600</span><span style="font:600 var(--fs-md)/1.2 var(--serif)">Why the Deities Cannot Act Separately</span></div>
<div class="specimen"><span class="meta">Body · 17 / 1.65</span><span>Maitreya’s answer turns toward Bhagavān before manifestation, the emergence of māyā, kāla, mahat and ahaṃkāra.</span></div>
<div class="specimen"><span class="meta">Devanāgarī verse</span><span class="deva-verse" lang="sa">सुखाय कर्माणि करोति लोको न तैः सुखं वान्यदुपारमं वा ।</span></div>
<div class="specimen"><span class="meta">IAST verse</span><span class="iast-verse">sukhāya karmāṇi karoti loko na taiḥ sukhaṁ vānyad upāramaṁ vā |</span></div>
<div class="specimen"><span class="meta">Interface · Sans 15</span><span style="font:400 var(--fs-sm)/1.5 var(--sans)">Canto 3, Chapters 5–7 · Published October 27, 2026</span></div>
<div class="specimen"><span class="meta">Eyebrow</span><span class="eyebrow" style="margin:0">Bhāgavata Purāṇa · Episode 13</span></div>
</div></section>

<section class="section"><div class="wrap">
<h2>Components</h2>
<h3 style="margin-top:var(--s5)">Status labels</h3>
<p><span class="status status-published">Published</span> <span class="status status-open">Registration open</span> <span class="status status-confirmed">Confirmed</span> <span class="status status-progress">In progress</span> <span class="status status-review">Under review</span> <span class="status status-tbc">Dates to come</span> <span class="status status-planned">Planned</span> <span class="status status-completed">Completed</span></p>
<h3 style="margin-top:var(--s5)">Buttons and links</h3>
<div class="actions" style="margin-top:0"><a class="btn btn-primary" href="#">Primary action</a><a class="btn" href="#">Secondary action</a><a class="text-link" href="#">Text link</a></div>
<h3 style="margin-top:var(--s6)">Source panel and interpretation block</h3>
<div class="grid grid-2"><div class="source-panel"><h3>Sources</h3><p style="margin:0">The primary text is the Bhāgavata Purāṇa, Canto 3, Chapters 5–7. G. V. Tagare’s English translation is a principal reference.</p></div>
<div class="interp"><p style="margin:0">Interpretations are set off with a navy rule, so a reader can always see where the text ends and the reading begins.</p></div></div>
<h3 style="margin-top:var(--s6)">Record row</h3>
<article class="record"><div class="when">Oct 27, 2026</div><div><h3><a href="#">Episode 13 · Canto 3, Chapters 5–7</a></h3><p>One line of summary.</p></div><span class="status status-published">Published</span></article>
<h3 style="margin-top:var(--s6)">Table</h3>
<div class="table-wrap"><table><thead><tr><th>Episode</th><th>Coverage</th><th>Primary source</th><th>Published</th></tr></thead><tbody><tr><td>12</td><td>Canto 3, Chapters 1–4</td><td>Tagare</td><td>Oct 11, 2026</td></tr><tr><td>13</td><td>Canto 3, Chapters 5–7</td><td>Tagare</td><td>Oct 27, 2026</td></tr></tbody></table></div>
<h3 style="margin-top:var(--s6)">Manuscript plate</h3>
<div class="grid grid-2">{PLATE_BHAG.format(lazy=' loading="lazy"')}<div class="meta"><p><strong>Image rules.</strong> Manuscripts sit in a frame beside the text, never under it, so both stay legible. Every image carries a caption with the object, the holding institution, the shelf mark, and the licence.</p><p>Images are served from the site as resized copies (640 and 1200 pixels wide) instead of full originals from Wikimedia or museum servers, and load lazily below the first screen. Alt text describes what is visible; the caption carries provenance.</p><p>Crops: 16:10 in page heads, 4:3 in the home hero, 21:8 strip on phones. Images are not darkened or tinted.</p></div></div>
</div></section>
'''
page("design-system.html", "Design system", "", ds, "Sattva Intelligence design system specification.")

(HERE / "content-sample.json").write_text(json.dumps({"courses": COURSES, "latest": [dict(when=a, title=b, href=c, summary=d, status=e[1]) for a, b, c, d, e in LATEST]}, ensure_ascii=False, indent=1), encoding="utf-8")
print("built", sorted(p.name for p in HERE.glob("*.html")))
