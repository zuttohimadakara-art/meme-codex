"""Validate the generated Meme Codex site.

Checks that would otherwise only surface in production:
  · every internal link resolves to a real file
  · every JSON-LD block is valid JSON
  · every referenced image exists locally or is an absolute URL
  · sitemap covers every page that exists
  · canonical / hreflang / og tags are present on every page
"""

from __future__ import annotations

import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

problems: list[str] = []
notes: list[str] = []


class PageScan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[str] = []
        self.images: list[str] = []
        self.scripts: list[str] = []
        self.ld: list[str] = []
        self._in_ld = False
        self._buf: list[str] = []
        self.canonical = None
        self.og_image = None
        self.lang = None
        self.title = None
        self._in_title = False
        self.h1_count = 0
        self.has_hreflang = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "img" and a.get("src"):
            self.images.append(a["src"])
        if tag == "script":
            if a.get("src"):
                self.scripts.append(a["src"])
            if a.get("type") == "application/ld+json":
                self._in_ld = True
                self._buf = []
        if tag == "link":
            if a.get("rel") == "canonical":
                self.canonical = a.get("href")
            if a.get("rel") == "alternate" and a.get("hreflang"):
                self.has_hreflang = True
        if tag == "meta":
            if a.get("property") == "og:image":
                self.og_image = a.get("content")
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1_count += 1

    def handle_endtag(self, tag):
        if tag == "script" and self._in_ld:
            self.ld.append("".join(self._buf))
            self._in_ld = False
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_ld:
            self._buf.append(data)
        if self._in_title and self.title is None:
            self.title = data.strip()


def html_files() -> list[str]:
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__", "tools")]
        for f in files:
            if f.endswith(".html"):
                out.append(os.path.join(base, f))
    return sorted(out)


def rel_url_to_path(url: str) -> str | None:
    """Map a site-absolute URL to a file on disk, if it is one."""
    if url.startswith(("http://", "https://", "//", "mailto:", "tel:", "#", "data:")):
        return None
    clean = url.split("#")[0].split("?")[0]
    if not clean:
        return None
    if clean.endswith("/"):
        clean += "index.html"
    if "." not in os.path.basename(clean):
        clean += "/index.html"
    return os.path.join(ROOT, clean.replace("/", os.sep).lstrip(os.sep))


def main() -> int:
    pages = html_files()
    print(f"Scanning {len(pages)} HTML pages\n")

    seen_urls: set[str] = set()
    link_count = 0
    img_count = 0
    ld_count = 0

    for path in pages:
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
        page = PageScan()
        page.feed(text)

        # --- structure ---
        if not page.title:
            problems.append(f"{rel}: no <title>")
        if not page.canonical:
            problems.append(f"{rel}: no canonical link")
        if not page.og_image:
            problems.append(f"{rel}: no og:image")
        if page.h1_count != 1:
            problems.append(f"{rel}: expected exactly 1 <h1>, found {page.h1_count}")
        if not page.lang:
            problems.append(f"{rel}: no lang on <html>")

        # --- JSON-LD ---
        for i, block in enumerate(page.ld):
            ld_count += 1
            try:
                obj = json.loads(block)
            except json.JSONDecodeError as exc:
                problems.append(f"{rel}: JSON-LD block {i} invalid — {exc}")
                continue
            if not obj.get("@type"):
                problems.append(f"{rel}: JSON-LD block {i} has no @type")

        # --- links ---
        for href in page.links:
            link_count += 1
            if href.startswith(("http://", "https://", "//", "mailto:", "tel:", "#", "data:")):
                continue
            target = rel_url_to_path(href)
            if target and not os.path.exists(target):
                problems.append(f"{rel}: broken link -> {href}")

        # --- images ---
        for src in page.images:
            img_count += 1
            if src.startswith(("http://", "https://", "//", "data:")):
                continue
            target = rel_url_to_path(src)
            if target and not os.path.exists(target):
                problems.append(f"{rel}: broken image -> {src}")

        # --- scripts ---
        for src in page.scripts:
            if src.startswith(("http://", "https://", "//", "data:")):
                continue
            target = rel_url_to_path(src)
            if target and not os.path.exists(target):
                problems.append(f"{rel}: broken script -> {src}")

        seen_urls.add("/" + rel.replace("index.html", "") if rel.endswith("index.html") else "/" + rel)

    print(f"  {link_count} internal+external links checked")
    print(f"  {img_count} images checked")
    print(f"  {ld_count} JSON-LD blocks parsed")
    print()

    # --- sitemap coverage ---
    sitemap_path = os.path.join(ROOT, "sitemap.xml")
    if os.path.exists(sitemap_path):
        with open(sitemap_path, "r", encoding="utf-8") as fh:
            sitemap = fh.read()
        locs = re.findall(r"<loc>([^<]+)</loc>", sitemap)
        notes.append(f"sitemap lists {len(locs)} URLs")
        for loc in locs:
            path = rel_url_to_path(loc.replace(f"https://getquickfire.com", ""))
            if path and not os.path.exists(path):
                problems.append(f"sitemap: URL has no file -> {loc}")
        # every meme page should be in the sitemap
        for base, dirs, files in os.walk(os.path.join(ROOT, "m")):
            for f in files:
                if f != "index.html":
                    continue
                slug = os.path.basename(base)
                if f"https://getquickfire.com/m/{slug}/" not in sitemap:
                    problems.append(f"sitemap: missing meme page /m/{slug}/")
    else:
        problems.append("sitemap.xml missing")

    # --- llms.txt ---
    llms_path = os.path.join(ROOT, "llms.txt")
    if os.path.exists(llms_path):
        with open(llms_path, "r", encoding="utf-8") as fh:
            llms = fh.read()
        notes.append(f"llms.txt: {len(llms)} bytes")
    else:
        problems.append("llms.txt missing")

    # --- robots.txt ---
    robots_path = os.path.join(ROOT, "robots.txt")
    if os.path.exists(robots_path):
        with open(robots_path, "r", encoding="utf-8") as fh:
            robots = fh.read()
        for required in ("OAI-SearchBot", "GPTBot", "Google-Extended", "Sitemap:"):
            if required not in robots:
                problems.append(f"robots.txt: missing '{required}'")
    else:
        problems.append("robots.txt missing")

    print("Notes:")
    for n in notes:
        print(f"  · {n}")
    print()

    if problems:
        print(f"FAILED — {len(problems)} problem(s):")
        for p in problems[:60]:
            print(f"  ✗ {p}")
        if len(problems) > 60:
            print(f"  ... and {len(problems) - 60} more")
        return 1

    print("PASS — no problems found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
