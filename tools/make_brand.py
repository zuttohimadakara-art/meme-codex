#!/usr/bin/env python3
"""
Meme Codex — brand asset generator.

Draws the app icons and the Open Graph card with Pillow so they stay in
lockstep with the palette in style.css. Everything is generated, so a colour
change in the stylesheet is one edit away from the icons.

Output:
  img/brand/favicon.svg        vector mark
  img/brand/icon-192.png       PWA icon
  img/brand/icon-512.png       PWA icon
  img/brand/maskable-512.png   PWA icon, safe-zone padded
  img/brand/apple-touch-icon.png
  img/brand/badge-96.png       notification badge
  img/og/brand.png             1200x630 Open Graph card
  offline.html                 service-worker fallback page

Usage: python tools/make_brand.py
"""

from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BG = (10, 10, 10)
ACCENT = (232, 189, 44)
FG = (240, 240, 240)
MUTED = (136, 136, 136)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


def font(size: int):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:  # noqa: BLE001
                continue
    return ImageFont.load_default()


def save(path: str, img: Image.Image) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, "PNG", optimize=True)
    print(f"  · {os.path.relpath(path, ROOT)}  {img.size[0]}x{img.size[1]}")


def mark(size: int, pad_ratio: float = 0.0, bg=BG) -> Image.Image:
    """The mark: a yellow M on the brand black, optically centred."""
    img = Image.new("RGB", (size, size), bg)
    draw = ImageDraw.Draw(img)
    inner = int(size * (1 - pad_ratio * 2))
    off = int(size * pad_ratio)
    f = font(int(inner * 0.74))
    text = "M"
    box = draw.textbbox((0, 0), text, font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    x = off + (inner - tw) // 2 - box[0]
    y = off + (inner - th) // 2 - box[1]
    draw.text((x, y), text, font=f, fill=ACCENT)
    return img


def og_card() -> Image.Image:
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    # A soft warm wash in the top-left corner, drawn per-pixel so it has
    # no hard edge (an ellipse overlay leaves a visible seam).
    wash = Image.new("L", (w, h), 0)
    wd = ImageDraw.Draw(wash)
    wd.ellipse([-420, -420, 620, 420], fill=64)
    wash = wash.filter(ImageFilter.GaussianBlur(160))
    glow = Image.new("RGB", (w, h), (232, 189, 44))
    img = Image.composite(glow, img, wash.point(lambda v: v))
    draw = ImageDraw.Draw(img)

    # The mark, drawn straight onto the card — pasting a square icon
    # would leave its own background visible as a box.
    fmark = font(104)
    draw.text((80, 86), "M", font=fmark, fill=ACCENT)

    draw.text((80, 250), "Moba", font=font(108), fill=FG)
    x = 80 + draw.textlength("Moba", font=font(108))
    draw.text((x, 250), "Meta", font=font(108), fill=ACCENT)

    draw.text((80, 392), "The China-server meta, decoded.",
              font=font(42), fill=MUTED)

    draw.text((80, 496), "Wild Rift CN  ·  Mobile Legends: Bang Bang",
              font=font(30), fill=(88, 88, 88))
    draw.text((80, 538), "getquickfire.com", font=font(28), fill=ACCENT)
    return img


FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <rect width="100" height="100" rx="18" fill="#0a0a0a"/>
  <text x="50" y="68" font-size="62" text-anchor="middle" fill="#E8BD2C"
        font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-weight="800">M</text>
</svg>
"""

OFFLINE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Offline — Meme Codex</title>
<meta name="description" content="This page needs the network. Entries you have already visited are still available offline.">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="https://getquickfire.com/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Meme Codex">
<meta property="og:title" content="Offline — Meme Codex">
<meta property="og:description" content="This page needs the network.">
<meta property="og:url" content="https://getquickfire.com/">
<meta property="og:image" content="https://getquickfire.com/img/og/brand.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/img/brand/favicon.svg">
<link rel="stylesheet" href="/style.css?v=2">
</head>
<body>
<main id="main" class="detail">
  <article class="detail-wrap">
    <header class="detail-head">
      <span class="eyebrow">Offline</span>
      <h1 class="detail-title">No connection<span class="accent">.</span></h1>
      <p class="detail-lede">This page needs the network. The entries you have already
      visited are still available offline.</p>
      <div class="detail-actions"><a class="copy-btn" href="/">Try again</a></div>
    </header>
  </article>
</main>
</body>
</html>
"""

NOT_FOUND_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found — Meme Codex</title>
<meta name="description" content="That page is not in the Codex. Browse 400+ internet memes by era, region and format instead.">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="https://getquickfire.com/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Meme Codex">
<meta property="og:title" content="Page not found — Meme Codex">
<meta property="og:description" content="That page is not in the Codex.">
<meta property="og:url" content="https://getquickfire.com/404.html">
<meta property="og:image" content="https://getquickfire.com/img/og/brand.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/img/brand/favicon.svg">
<link rel="stylesheet" href="/style.css?v=2">
</head>
<body>
<main id="main" class="detail">
  <article class="detail-wrap">
    <header class="detail-head">
      <span class="eyebrow">404</span>
      <h1 class="detail-title">Not in the Codex<span class="accent">.</span></h1>
      <p class="detail-lede">That page does not exist. There are 400+ memes in here, though —
      try the era, region or format index.</p>
      <div class="detail-actions">
        <a class="copy-btn" href="/">Browse the codex</a>
        <a class="copy-btn" href="/rank/4/">Sovereign tier</a>
        <a class="copy-btn" href="/lane/jungle/">Jungle</a>
      </div>
    </header>
  </article>
</main>
</body>
</html>
"""


def main() -> int:
    print("Generating brand assets")

    brand = os.path.join(ROOT, "img", "brand")
    os.makedirs(brand, exist_ok=True)

    favicon = os.path.join(brand, "favicon.svg")
    with open(favicon, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(FAVICON_SVG)
    print(f"  · img/brand/favicon.svg")

    save(os.path.join(brand, "icon-192.png"), mark(192))
    save(os.path.join(brand, "icon-512.png"), mark(512))
    # Maskable icons get cropped to a circle on some launchers, so the
    # mark is drawn inside the 80% safe zone.
    save(os.path.join(brand, "maskable-512.png"), mark(512, pad_ratio=0.16))
    save(os.path.join(brand, "apple-touch-icon.png"), mark(180))
    save(os.path.join(brand, "badge-96.png"), mark(96))
    save(os.path.join(ROOT, "img", "og", "brand.png"), og_card())

    offline = os.path.join(ROOT, "offline.html")
    with open(offline, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(OFFLINE_HTML)
    print("  · offline.html")

    notfound = os.path.join(ROOT, "404.html")
    with open(notfound, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(NOT_FOUND_HTML)
    print("  · 404.html")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
