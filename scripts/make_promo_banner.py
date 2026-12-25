"""Create a 384-dot promo banner (name + URL + QR code) for the print head.

Output (384 px wide, pure black on white - 1-bit friendly):
  photos/promo-banner.png     - English (QR -> https://vladi500k.github.io/FunPrint/)
  photos/promo-banner-bg.png  - Bulgarian (QR -> https://vladi500k.github.io/FunPrint/bg/)

Print it with:  python bridge.py --image photos\\promo-banner.png

Requires: segno (QR code) - python -m pip install segno
Usage: python scripts/make_promo_banner.py [--lang en|bg|both] [--url URL]
"""
import argparse
import io
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS = os.path.join(ROOT, "photos")
SITE = "https://vladi500k.github.io/FunPrint/"
SITE_BG = "https://vladi500k.github.io/FunPrint/bg/"
W = 384  # print head width in dots

TEXT = {
    "en": {
        "file": "promo-banner.png",
        "url": SITE,
        "lines": ["Print from any Windows app", "to FunPrint MX06 / Mini"],
        "link": "vladi500k.github.io/FunPrint",
        "repo": "github.com/vladi500k/FunPrint",
        "foot": "MIT - free - open source",
    },
    "bg": {
        "file": "promo-banner-bg.png",
        "url": SITE_BG,
        "lines": ["Печат от всяка Windows програма", "към FunPrint MX06 / Mini"],
        "link": "vladi500k.github.io/FunPrint/bg",
        "repo": "github.com/vladi500k/FunPrint",
        "foot": "MIT - безплатно - open source",
    },
}


def font(name, size):
    for f in (name, "segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu", "/Library/Fonts"):
            try:
                return ImageFont.truetype(os.path.join(d, f), size)
            except Exception:
                continue
    return ImageFont.load_default()


def centered(d, txt, f, y, fill=0):
    w = d.textbbox((0, 0), txt, font=f)[2]
    d.text(((W - w) // 2, y), txt, font=f, fill=fill)


def centered_band(d, txt, f, band_h, fill=255):
    bb = d.textbbox((0, 0), txt, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - w) // 2 - bb[0], (band_h - h) // 2 - bb[1]), txt, font=f, fill=fill)


def qr_image(url, scale=7, border=4):
    """QR code as a 1-bit PIL image (segno, pure Python, no Pillow plugin needed)."""
    import segno

    qr = segno.make(url, error="m")
    buf = io.BytesIO()
    qr.save(buf, kind="png", scale=scale, border=border, dark="#000000", light="#ffffff")
    buf.seek(0)
    return Image.open(buf).convert("L")


def save(img, name):
    out = os.path.join(PHOTOS, name)
    img.save(out)
    # keep the GitHub Pages copy in sync
    site_dir = os.path.join(ROOT, "docs", "assets", "img")
    os.makedirs(site_dir, exist_ok=True)
    img.save(os.path.join(site_dir, name))
    print("saved:", out, f"({img.width}x{img.height})")
    return out


def make_banner(lang, url=None):
    t = TEXT[lang]
    url = url or t["url"]
    f_band = font("segoeuib.ttf", 38)
    f_sub = font("segoeuib.ttf", 21)
    f_link = font("segoeuib.ttf", 19)
    f_small = font("segoeui.ttf", 15)

    qr = qr_image(url)
    band_h = 72
    sub_h = 28 * len(t["lines"])
    pad = 10
    H = band_h + pad + sub_h + pad + qr.height + pad + 26 + 22 + 20 + pad

    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)

    # black title band with white text
    d.rectangle((0, 0, W - 1, band_h - 1), fill=0)
    centered_band(d, "FunPrintBridge", f_band, band_h)

    y = band_h + pad
    for ln in t["lines"]:
        centered(d, ln, f_sub, y)
        y += 28

    y += pad
    img.paste(qr, ((W - qr.width) // 2, y))
    y += qr.height + pad

    centered(d, t["link"], f_link, y)
    y += 26
    centered(d, t["repo"], f_small, y)
    y += 22
    centered(d, t["foot"], f_small, y)

    # crop to the ink bbox (the band already keeps the full 384 width)
    bbox = img.point(lambda p: 255 if p < 245 else 0).getbbox()
    if bbox:
        img = img.crop(bbox)
    return save(img, t["file"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="FunPrintBridge promo banner (384 dots)")
    ap.add_argument("--lang", choices=("en", "bg", "both"), default="both")
    ap.add_argument("--url", help="override the QR / URL text target")
    args = ap.parse_args()
    os.makedirs(PHOTOS, exist_ok=True)
    langs = ("en", "bg") if args.lang == "both" else (args.lang,)
    for lang in langs:
        make_banner(lang, args.url)
