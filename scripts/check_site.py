"""Validate the GitHub Pages site (docs/): JSON-LD, sitemap, links to local assets.

Usage: python scripts/check_site.py
Exit code 0 = all checks passed.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
PAGES = [
    os.path.join(DOCS, "index.html"),
    os.path.join(DOCS, "bg", "index.html"),
    os.path.join(DOCS, "shop", "index.html"),
    os.path.join(DOCS, "bg", "shop", "index.html"),
]

errors = []


def check(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        errors.append(msg)


for page in PAGES:
    rel = os.path.relpath(page, DOCS)
    html = open(page, encoding="utf-8").read()

    blocks = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    check(len(blocks) >= 2, f"{rel}: JSON-LD blocks found ({len(blocks)})")
    for i, b in enumerate(blocks, 1):
        try:
            data = json.loads(b)
            check(True, f"{rel}: JSON-LD #{i} is valid JSON ({data.get('@type')})")
        except Exception as e:
            check(False, f"{rel}: JSON-LD #{i} invalid: {e}")

    for tag in ("<title>", 'name="description"', 'rel="canonical"', 'hreflang="bg"',
                'hreflang="en"', 'property="og:image"', 'name="twitter:card"'):
        check(tag in html, f"{rel}: has {tag}")

    imgs = re.findall(r'<img[^>]+src="([^"#]+)"', html)
    check(bool(imgs), f"{rel}: images referenced ({len(imgs)})")
    for src in imgs:
        path = os.path.normpath(os.path.join(os.path.dirname(page), src))
        check(os.path.exists(path), f"{rel}: image exists -> {src}")

    css = re.findall(r'<link rel="stylesheet" href="([^"]+)"', html)
    for href in css:
        path = os.path.normpath(os.path.join(os.path.dirname(page), href))
        check(os.path.exists(path), f"{rel}: stylesheet exists -> {href}")

try:
    tree = ET.parse(os.path.join(DOCS, "sitemap.xml"))
    urls = [e.text for e in tree.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    check(len(urls) == 4, f"sitemap.xml: {len(urls)} urls")
except Exception as e:
    check(False, f"sitemap.xml invalid: {e}")

check(os.path.exists(os.path.join(DOCS, "robots.txt")), "robots.txt present")
check(os.path.exists(os.path.join(DOCS, ".nojekyll")), ".nojekyll present")

print()
if errors:
    print("SITE CHECK FAILED:", len(errors), "problem(s)")
    sys.exit(1)
print("SITE CHECK PASSED")
