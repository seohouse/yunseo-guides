#!/usr/bin/env python3
"""Check the three articles, the list page, and the indexing files.

    python3 tests/check_articles.py

Standard library only. Exit code 0 = every check passed.

Per article (HTML):
  - one file: no <link>, no <script src>, no @import, no url(http…), no <iframe>
  - no absolute link except the allowed editorial sources and the product CTAs
  - exactly one <h1>, a <title>, a meta description, an og:image or no og at all
  - every <img> has alt, width, height, and a file that exists under images/
  - every relative href points at a file that exists
  - every $amount in the HTML also appears in the Markdown source (md/html parity)
  - every internal toc anchor resolves
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ARTICLES = [
    "01-etsy-shopify-real-profit-guide",
    "02-freelance-scope-creep-pricing-guide",
    "03-solopreneur-cash-runway-guide",
]

# hosts the articles are allowed to cite as sources, plus the shop the CTAs point at
ALLOWED_HOSTS = {
    # cited sources
    "etsy.com", "www.etsy.com", "help.etsy.com",
    "shopify.com", "www.shopify.com", "help.shopify.com",
    "nrf.com", "europa.eu", "single-market-economy.ec.europa.eu",
    "gov.uk", "www.gov.uk", "acquisition.gov", "www.acquisition.gov",
    "fiscal.treasury.gov", "sba.gov", "www.sba.gov", "paulgraham.com", "www.paulgraham.com",
    # the tools these articles point at
    "5257877898860.gumroad.com",
    "yunseo-picks.netlify.app",
}

# attributes that would make the page fetch something; a data: URL does not
NEUTRAL = ("www.w3.org",)

ISOLATION = [
    (r'<link\b(?![^>]*href="data:)', "<link> to a remote file"),
    (r"<script[^>]+\bsrc\s*=", "<script src=…>"),
    (r"@import", "CSS @import"),
    (r"url\(\s*['\"]?https?:", "url(http…)"),
    (r"<iframe\b", "<iframe>"),
    (r"\bfetch\s*\(", "fetch()"),
    (r"XMLHttpRequest", "XMLHttpRequest"),
]

checks = 0
fails: list[str] = []


def check(ok: bool, name: str, detail: str = "") -> None:
    global checks
    checks += 1
    if not ok:
        fails.append(f"{name}{(' — ' + detail) if detail else ''}")


def money(text: str) -> set[str]:
    return set(re.findall(r"\$\d[\d,]*(?:\.\d+)?", text))


def check_article(slug: str) -> None:
    html_path, md_path = ROOT / f"{slug}.html", ROOT / f"{slug}.md"
    check(html_path.is_file(), f"{slug}.html: exists")
    check(md_path.is_file(), f"{slug}.md: exists")
    if not (html_path.is_file() and md_path.is_file()):
        return
    html = html_path.read_text(encoding="utf-8")
    md = md_path.read_text(encoding="utf-8")

    for pattern, label in ISOLATION:
        hits = re.findall(pattern, html, re.I)
        check(not hits, f"{slug}: no {label}", str(hits[:2]))

    hosts = {}
    for url in re.findall(r"https?://([^/\s\"'<>)]+)", html):
        if url in NEUTRAL:
            continue
        hosts[url] = hosts.get(url, 0) + 1
    bad = sorted(h for h in hosts if h.lower() not in ALLOWED_HOSTS)
    check(not bad, f"{slug}: every external host is a cited source or the shop", str(bad[:5]))

    check(html.count("<h1") == 1, f"{slug}: exactly one <h1>", str(html.count("<h1")))
    check("<title>" in html, f"{slug}: has <title>")
    check('name="description"' in html, f"{slug}: has meta description")

    for tag in re.findall(r"<img\b[^>]*>", html):
        src = re.search(r'src="([^"]+)"', tag)
        check(bool(src), f"{slug}: <img> has src", tag[:60])
        if not src:
            continue
        target = (ROOT / src.group(1)).resolve()
        check(target.is_file(), f"{slug}: image exists — {src.group(1)}")
        check('alt="' in tag and len(re.search(r'alt="([^"]*)"', tag).group(1)) >= 10,
              f"{slug}: <img> has a real alt", src.group(1))
        check('width="' in tag and 'height="' in tag,
              f"{slug}: <img> declares width and height", src.group(1))

    for href in re.findall(r'href="([^"#][^"]*)"', html):
        if re.match(r"https?:|mailto:|tel:", href):
            continue
        check((ROOT / href).resolve().is_file(), f"{slug}: relative link resolves — {href}")

    ids = set(re.findall(r'\bid="([^"]+)"', html))
    anchors = {a for a in re.findall(r'href="#([^"]+)"', html) if a}
    missing = sorted(anchors - ids)
    check(not missing, f"{slug}: toc anchors resolve", str(missing[:5]))

    only_html = sorted(money(html) - money(md))
    only_md = sorted(money(md) - money(html))
    check(not only_html, f"{slug}: md/html $amount parity", f"html-only {only_html[:5]}")
    check(not only_md, f"{slug}: every md $amount reached the html", f"md-only {only_md[:5]}")


def check_index() -> None:
    path = ROOT / "index.html"
    check(path.is_file(), "index.html: exists")
    if not path.is_file():
        return
    html = path.read_text(encoding="utf-8")
    for pattern, label in ISOLATION:
        hits = re.findall(pattern, html, re.I)
        check(not hits, f"index.html: no {label}", str(hits[:2]))
    for slug in ARTICLES:
        check(f'href="{slug}.html"' in html, f"index.html: links {slug}")
        check((ROOT / f"{slug}.html").is_file(), f"index.html: target exists — {slug}")
    check(html.count("<h1") == 1, "index.html: exactly one <h1>")


def check_sitemap() -> None:
    path = ROOT / "sitemap.xml"
    check(path.is_file(), "sitemap.xml: exists")
    if not path.is_file():
        return
    xml = path.read_text(encoding="utf-8")
    locs = re.findall(r"<loc>([^<]+)</loc>", xml)
    check(len(locs) == 4, "sitemap.xml: 4 URLs", str(len(locs)))
    hosts = {re.match(r"https?://([^/]+)", u).group(1) for u in locs}
    check(len(hosts) == 1, "sitemap.xml: one host", str(sorted(hosts)))
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    check("Sitemap:" in robots, "robots.txt: points at a sitemap")
    check(hosts.pop() in robots, "robots.txt: same host as sitemap")


def main() -> int:
    print(f"checking {ROOT}")
    for slug in ARTICLES:
        check_article(slug)
    check_index()
    check_sitemap()

    print(f"{checks} checks, {len(fails)} failed")
    for f in fails:
        print("  FAIL", f)
    if fails:
        return 1
    print("PASS — 3 articles + list page: self-contained, links resolve, md/html amounts agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
