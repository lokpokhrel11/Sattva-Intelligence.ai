#!/usr/bin/env python3
"""Checks every external link on the site and reports the ones that fail.

Run by hand from GitHub Actions ("Check external links", Run workflow) or
locally with network access:  python3 scripts/check_external_links.py
It only reads pages and writes a report; it changes nothing on the site.
Some sites (LinkedIn, some museums) refuse automated requests; those are
listed separately as "could not verify" rather than as broken.
"""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
UA = "Mozilla/5.0 (compatible; SattvaIntelligenceLinkCheck/1.0; +https://lokpokhrel11.github.io/Sattva-Intelligence.ai/)"
REFUSE_BOTS = ("linkedin.com",)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src") and v and v.startswith(("http://", "https://")):
                self.urls.add(v.split("#")[0])


def collect():
    found = {}
    for page in sorted(ROOT.glob("*.html")) + sorted(ROOT.glob("verses/*.html")):
        p = Links()
        p.feed(page.read_text(encoding="utf-8"))
        for u in p.urls:
            found.setdefault(u, []).append(page.relative_to(ROOT).as_posix())
    return found


def check(url):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                return url, r.status, ""
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 429, 400):
                continue
            return url, e.code, str(e.reason)
        except Exception as e:  # network errors, timeouts
            if method == "HEAD":
                continue
            return url, None, type(e).__name__
    return url, None, "no response"


def main():
    found = collect()
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, sorted(found)))
    broken, unverified = [], []
    for url, status, why in results:
        if status and status < 400:
            continue
        line = f"- {url} ({status or why}) on {', '.join(sorted(set(found[url]))[:4])}"
        (unverified if any(h in url for h in REFUSE_BOTS) or status in (403, 429) else broken).append(line)
    print(f"Checked {len(results)} external links.")
    print(f"Broken: {len(broken)}"); print("\n".join(broken))
    print(f"Could not verify (site refuses automated checks): {len(unverified)}"); print("\n".join(unverified))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
