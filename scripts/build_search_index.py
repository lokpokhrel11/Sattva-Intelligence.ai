#!/usr/bin/env python3
"""Build a static, same-origin search index from sitemap-listed HTML pages."""
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"script", "style", "nav", "footer"}

class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.title = []
        self.in_title = False
        self.in_main = False
        self.main_found = False
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True
        if tag == "main":
            self.in_main = True
            self.main_found = True
        if tag in SKIP or (tag == "header" and dict(attrs).get("class", "") == "site-header"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "main":
            self.in_main = False
        if tag in SKIP or tag == "header" and self.skip:
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)
        if self.in_main and not self.skip:
            self.parts.append(data)

def kind(url):
    """Result category shown on the search page."""
    if url.startswith("verses/"):
        return "Verse record"
    if re.fullmatch(r"episode-\d\d\.html", url):
        return "Episode"
    if url == "episode-13-research.html" or url.endswith("-research.html"):
        return "Research companion"
    if url.startswith("canto-"):
        return "Canto"
    if url in ("episodes.html", "verse-index.html", "concept-index.html", "sanskrit-terms.html", "sanskrit-grammar.html"):
        return "Index and Sanskrit study"
    if url.startswith(("indic-minds", "indic-wisdom")):
        return "Series and essays"
    if url.startswith("seminars/"):
        return "Seminars"
    if url.startswith("teaching"):
        return "Teaching"
    return "About the project"


def build():
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    urls = re.findall(r"<loc>\s*(.*?)\s*</loc>", sitemap)
    docs = []
    for absolute in urls:
        parsed = urlparse(html.unescape(absolute))
        filename = unquote(parsed.path.split("/Sattva-Intelligence.ai/", 1)[-1]) or "index.html"
        if not filename.endswith(".html") or filename == "search.html" or filename.startswith(".") or ".." in filename or filename.count("/") > (2 if filename.startswith("teaching/") else 1):
            continue
        file = ROOT / filename
        if not file.is_file():
            raise SystemExit(f"Sitemap references missing file: {filename}")
        parser = Extract()
        parser.feed(file.read_text(encoding="utf-8"))
        if not parser.main_found:
            raise SystemExit(f"No main element: {filename}")
        title = " ".join("".join(parser.title).split())
        title = re.sub(r"\s*[—·|]\s*Sattva Intelligence.*$", "", title)
        body = " ".join(" ".join(parser.parts).split())
        docs.append({"url": filename, "title": title, "type": kind(filename), "text": body})
    output = ROOT / "search-index.json"
    output.write_text(json.dumps({"version": 1, "documents": docs}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Indexed {len(docs)} pages in {output.name} ({output.stat().st_size} bytes)")

if __name__ == "__main__":
    build()
