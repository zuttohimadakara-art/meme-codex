"""Assemble a clean static deploy tree.

The repo root holds the generator, the raw upstream payloads and the build
scripts as well as the site. A deploy should carry only the site.
"""
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "meme-codex-dist")

FILES = [
    "index.html", "app.js", "style.css", "i18n.js", "consent.js", "sw.js",
    "manifest.webmanifest", "offline.html", "404.html",
    "robots.txt", "sitemap.xml", "llms.txt", "CNAME",
]
DIRS = ["about", "privacy", "c", "mlbb", "rank", "lane", "tier", "counters",
        "img", "data"]

if os.path.isdir(DIST):
    shutil.rmtree(DIST)
os.makedirs(DIST, exist_ok=True)

copied = 0
for name in FILES:
    src = os.path.join(ROOT, name)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(DIST, name))
        copied += 1
    else:
        print(f"  ! missing {name}")

for name in DIRS:
    src = os.path.join(ROOT, name)
    if not os.path.isdir(src):
        continue
    dst = os.path.join(DIST, name)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("raw", "_*.py", "*.pyc"))
    for base, _dirs, files in os.walk(dst):
        copied += len(files)

total = 0
for base, _dirs, files in os.walk(DIST):
    for f in files:
        total += os.path.getsize(os.path.join(base, f))

print(f"deploy tree: {DIST}")
print(f"  files: {copied}")
print(f"  size : {total / 1_048_576:.2f} MB")
print(f"  index.html present: {os.path.exists(os.path.join(DIST, 'index.html'))}")
