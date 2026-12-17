# Publishing a new episode

Use this checklist for each new Bhāgavata Purāṇa companion page. Keep the episode's claims, Sanskrit readings, and verse references under separate scholarly review; the automated checks only validate website structure.

## Before publishing

- [ ] Add one record to `content/episodes.json`: number, title, page, canto, chapters, coverage, sources, video publication date (verified in YouTube Studio) and video ID. The title typed here is the one the Episode Index and homepage will show.
- [ ] Create `episode-NN.html` using the established companion-page structure, with the same title in its `<h1>` and `<title>`. Put `data-toc` on its `<main>` (the "On this page" list is built from its section headings), an empty `<!-- BUILD:episode-facts --><!-- /BUILD -->` region at the end of the page head, and `<!-- BUILD:episode-nav --><!-- /BUILD -->` just before `</main>`. No hand-made previous/next links are needed.
- [ ] Add the page to `PAGES` in `scripts/update_nav.py`, then run `python3 scripts/update_nav.py` (menu, breadcrumb and icons).
- [ ] Run `python3 scripts/build_content.py`. It rewrites the Episode Index table, canto cards, episodes-by-canto list, episode count and the homepage "Latest episode" line, writes the facts strip and the "Continue the series" navigation on every episode page (publication order and text order), rebuilds the Corrections Log table from `content/corrections.json`, and lists any disagreement between records and pages in `docs/content-conflicts.md`. Resolve each one by editing the record or the page; nothing is changed automatically.
- [ ] Verify the episode title, canto/chapter coverage, and exact YouTube link and timestamps.
- [ ] Review Sanskrit IAST, Devanāgarī, translation attribution, verse numbering, and source notes.
- [ ] Do not edit the marked `<!-- BUILD:... -->` regions of `episodes.html` or `index.html` by hand; they are rewritten from the records.
- [ ] Update `verse-index.html`, `concept-index.html`, `sanskrit-terms.html`, and `sanskrit-grammar.html` where relevant. Do not add unsupported entries merely for completeness.
- [ ] For each verse with Sanskrit notes, add `content/verses/bp-C-CH-V.html` (copy an existing one), a `<!-- BUILD:verse-stub bp-C-CH-V --><!-- /BUILD -->` line under the episode's heading on `sanskrit-grammar.html`, and a Verse Index row linking `verses/bp-C-CH-V.html`. Then run `python3 scripts/build_verses.py`: it writes the verse pages, fills the Grammar page list, rebuilds the canto pages (`canto-N.html`) and their sitemap entries. Never edit files in `verses/` directly. When the series reaches a new canto, add its chapter count to `content/texts.json`.
- [ ] Add the new companion page URL to `sitemap.xml`; use the current `https://lokpokhrel11.github.io/Sattva-Intelligence.ai/` base.
- [ ] Check the canonical URL, navigation, mobile layout, and citation block. Distinguish the YouTube video's publication date from the webpage's own publication/update date.
- [ ] Check all internal links, fragment anchors, media embeds, and citations.

## After publishing

- [ ] In GitHub Actions, confirm that **Build search index** finishes successfully, including its separate **audit** job.
- [ ] Confirm `search-index.json` contains the new `episode-NN.html` entry. The search index is generated from sitemap-listed pages; do not edit it by hand unless recovering from a failed build.
- [ ] Test the live `search.html` page with the new episode title, a key concept, a Sanskrit term, and a verse reference.
- [ ] Verify the new episode URL and related index links in a mobile browser.
- [ ] If GitHub Actions reports a failed link audit, fix the broken target/anchor or sitemap omission before considering the release complete.
- [ ] Request indexing in Google Search Console if appropriate; sitemap inclusion alone does not guarantee Google indexing.

## Local checks

Run from the repository root:

```sh
python3 scripts/update_nav.py
python3 scripts/build_content.py
python3 scripts/build_verses.py
python3 scripts/audit_site.py
python3 scripts/build_search_index.py
```

The audit checks local targets, fragment anchors, and sitemap coverage. It does **not** verify external links, YouTube availability, scholarly accuracy, or rendering across devices.

## Corrections

Add each correction to `content/corrections.json`, then run `python3 scripts/build_content.py`. The Corrections Log table and the correction count on the episode page update together.

## Indic Minds

Episode titles, sources and status live in `content/indic-minds.json`. When an episode is published, set its status to `published` and add its video ID; `python3 scripts/build_content.py` moves it from the Planned list to the Published table and updates the status sentence.

## Teaching updates

Course facts live in `content/courses.json` (status: registration-open, confirmed, accepted-dates-pending, completed, archived). After editing, run `python3 scripts/build_content.py`; the homepage "Upcoming teaching" list, the jump links at the top of `teaching-learning.html` and the status label on each course section are rebuilt from it. The course descriptions on `teaching-learning.html` and the paragraph on `about.html` are still edited by hand.
