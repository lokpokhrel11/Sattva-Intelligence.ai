# Maintaining the Sattva Intelligence website

This guide explains how the site is put together and how to add new material without redesigning anything. The step-by-step list for a new episode is in `PUBLISHING_CHECKLIST.md`; this guide explains the parts that checklist relies on.

## How the site is built

The site is plain HTML, CSS and a little JavaScript, served free by GitHub Pages from the `main` branch. There is no database and no paid service.

Most of each page is written by hand. A small number of facts appear on several pages (an episode's title, its chapters, its video date, a course's status), and those facts are typed once, in a record file, and copied into the pages by a script. This is what keeps the Episode Index, the homepage and the episode pages from drifting apart.

## Where things live

| What | Where | Edited by |
| --- | --- | --- |
| Episode facts (title, chapters, sources, video date, video ID) | `content/episodes.json` | You |
| Courses and their status | `content/courses.json` | You |
| Corrections | `content/corrections.json` | You |
| Indic Minds episodes and status | `content/indic-minds.json` | You |
| Research records (empty until approved) | `content/research.json` | You |
| Chapters per canto | `content/texts.json` | You, when the series reaches a new canto |
| Episode pages, essays, method, about, teaching descriptions | the `.html` files | You |
| Sanskrit notes for each verse | `content/verses/bp-*.html`, one file per verse (Sanskrit, IAST, grammar table, notes) | You |
| Introduction and episode-by-episode notes on the Grammar page | `sanskrit-grammar.html` | You |
| Menu, breadcrumbs, tab icons, link-preview tags | `scripts/update_nav.py` writes them | Script |
| Episode Index table, canto cards, homepage lists, episode facts strip and navigation, Corrections Log table, course status labels, Indic Minds lists | marked regions in the pages, written by `scripts/build_content.py` | Script |
| Verse records (`verses/`) and canto pages (`canto-1.html` and so on) | written by `scripts/build_verses.py` | Script |
| Search index (`search-index.json`) | written by GitHub after every change to `main` | GitHub |

Never edit by hand anything between `<!-- BUILD:... -->` and `<!-- /BUILD -->`, any file in `verses/` (edit `content/verses/` instead), the `canto-*.html` pages, or `search-index.json`. Your change would be overwritten the next time the scripts run. Change the record or the source entry instead.

## The four commands

Run these from the top folder of the repository after any change. Each one is safe to run again and again.

```sh
python3 scripts/update_nav.py      # menu, breadcrumbs, icons on every page
python3 scripts/build_content.py   # pages that repeat facts from content/*.json
python3 scripts/build_verses.py    # verse records and canto pages
python3 scripts/audit_site.py      # checks every internal link, anchor and sitemap entry
```

`build_content.py` also writes `docs/content-conflicts.md`: a list of places where a record and a page disagree (for example, an episode title that differs between the Episode Index and the episode's own heading). It never decides which is right. Read the list, correct whichever is wrong, and run the command again.

## Common tasks

**A new episode.** Add its record to `content/episodes.json`, write `episode-NN.html` from an existing episode page, add the page to `PAGES` in `scripts/update_nav.py`, then run the four commands. The Episode Index, canto cards, canto page, homepage "Latest episode" and "Latest episodes", and the previous and next links on the neighbouring episodes all update by themselves. Full list: `PUBLISHING_CHECKLIST.md`.

**Sanskrit notes for a verse.** Copy an existing file in `content/verses/` to a new one named after the verse, such as `bp-3-5-2.html` (canto, chapter, verse; a range adds the last verse, as in `bp-1-9-27-28.html`), and replace its Sanskrit, IAST, grammar table and notes. On `sanskrit-grammar.html`, under the right episode heading, add one line: `<!-- BUILD:verse-stub bp-3-5-2 --><!-- /BUILD -->`. Add a row for the verse in `verse-index.html` with a link to `verses/bp-3-5-2.html`. Run `build_verses.py`: the verse page appears in `verses/`, listed on the Grammar page with its topic from the Verse Index, and linked from the Verse Index and the canto page, showing the episodes that discuss it. Old links to `sanskrit-grammar.html#bp-...` keep working; they open the verse page.

**A correction.** Add a record to `content/corrections.json` (date, episode, what was stated, the correction, status) and run `build_content.py`. The Corrections Log and the correction count on that episode's page update together. A date can be a full date or just the month (`2026-08`).

**A course.** Edit `content/courses.json`. The status is one of `registration-open`, `confirmed`, `accepted-dates-pending`, `completed`, `archived`. Run `build_content.py`; the homepage teaching list, the course's status label and the jump links on Teaching & Learning follow. The course description itself is written in `teaching-learning.html`, and the paragraph on `about.html` is edited by hand.

**An Indic Minds episode is published.** In `content/indic-minds.json`, set its `status` to `published` and add its `video` ID. Run `build_content.py`; it moves from Planned to Published.

**An Indic Wisdom piece.** Add it to `indic-wisdom.html` by hand, with the label "Video, with essay on this site" or "External article", following the existing entries. A hosted essay is a new page like `indic-wisdom-01.html`, added to `PAGES` in `update_nav.py` and to `sitemap.xml`.

**A new menu item or page.** Edit `MENU` or `PAGES` at the top of `scripts/update_nav.py` and run it. Every page gets the same menu. New ordinary pages also go in `sitemap.xml`; the audit will say if one is missing.

**Research records.** Add approved items to `content/research.json` (type, title, status, optional date, venue, summary, citation and link; the file lists the allowed types and statuses). While the list is empty, `research.html` keeps its "Under Development" notice. Once it has records, `build_content.py` replaces the notice with the four research areas and the records grouped by type, each with its status; a citation is shown only for items marked published. To bring Research back into the menu, add it to `MENU` in `scripts/update_nav.py`; the homepage section is kept in an HTML comment marked `RESEARCH-HIDDEN` in `index.html`, ready to restore.

## Look and images

Dark is the default; the moon/sun button switches to light, and the choice is remembered on that device. All colours are set as variables near the top of `styles.css`, with the light theme's values in the block marked "Light theme". Change a colour there, not in individual rules. The header band, framed manuscripts, buttons and footer are set in the block marked "SI-UX-1 visual system" at the end of `styles.css`; a new page header with a manuscript needs its image added to the list of framed headers there.

Fonts are served from the site itself (`fonts/`, SIL Open Font License), so there is no request to Google.

Header images: use only public-domain or your own images, and give each a caption naming the object, the holding institution, the shelf mark or accession number, and the licence. Save a resized copy (about 1600 pixels wide, JPEG) in `images/headers/` rather than linking a full-size original from Wikimedia or a museum.

## What GitHub does by itself

After every change to `main`, GitHub rebuilds the search index, re-runs the link audit, and checks that the generated pages match the records. If a page has drifted, that check fails and says which page. On a pull request it also runs the browser tests, including the Bhagavad Gītā app in Chromium and, as a non-blocking check, in WebKit (Safari's engine).

Outside links are checked only when you ask: in GitHub, open Actions, choose "Check external links", and press "Run workflow". Some sites, such as LinkedIn, refuse automated checks; those are listed as "could not verify" rather than broken.

## Putting changes live

Work happens on a separate branch (currently `redesign/si-ux`). Nothing reaches the public site until that branch is merged into `main`, and that happens only with your approval. When styles or scripts change, the version number after `styles.css?v=` and `site.js?v=` in every page, and the cache name in `service-worker.js`, are raised so returning visitors get the new files.

## What the checks do not cover

The scripts and tests check structure: links, anchors, records against pages, canonical addresses, the app icons, and layout on narrow screens. They do not check scholarly accuracy, Sanskrit readings, translations or citations. Those stay with your own review before anything is published.
