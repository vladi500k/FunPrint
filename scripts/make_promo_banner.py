"""Create 384-dot promo banners for the print head.

Two styles, both 384 px wide and pure black on white (1-bit friendly):

  style=qr    - square banner with a QR code (segno)
                photos/promo-banner.png, photos/promo-banner-bg.png
  style=long  - long receipt-style banner with the URL in big letters, no QR
                photos/promo-banner-long.png, photos/promo-banner-long-bg.png

Print them with:  python bridge.py --image photos\\promo-banner-long.png

Requires: segno (QR code only) - python -m pip install segno
Usage: python scripts/make_promo_banner.py [--lang en|bg|both] [--style qr|long|both] [--url URL]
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

LONG_TEXT = {
    "en": {
        "file": "promo-banner-long.png",
        "head": ["PRINT FROM ANY WINDOWS APP", "to FunPrint MX06 / Mini - 58 mm BLE"],
        "sections": [
            ("HOW IT WORKS", [
                "1. Ctrl+P in Word, Notepad, IrfanView...",
                "2. Pick the printer \"FunPrint MX06\"",
                "3. bridge.py -> Ghostscript -> BLE",
                "4. Paper comes out. That's it.",
            ]),
            ("WHAT YOU GET", [
                "384 dots / 203 dpi, 1-bit",
                "endless paper - any height",
                "IrfanView / photos at 1:1",
                "no phone app, no vendor driver",
                "MIT license - free forever",
            ]),
        ],
        "url": ["vladi500k.github.io", "/FunPrint"],
        "repo": "github.com/vladi500k/FunPrint",
        "sections2": [
            ("TRY IT (3 COMMANDS)", [
                "git clone https://github.com/vladi500k/FunPrint.git",
                "powershell -File .\\install.ps1",
                "Start_FunPrint.bat",
            ]),
            ("WHY YOU NEED IT", [
                "Because \"first copy the file to the phone\"",
                "is not a print workflow.",
                "Your phone app is now officially unemployed.",
            ]),
            ("QUICK FAQ", [
                "Q: Drivers?   A: None. PS port to a file.",
                "Q: Phone app?   A: No. BLE straight to it.",
                "Q: Page limit?   A: None. Endless paper.",
                "Q: Price?   A: MIT. Free, forever.",
            ]),
            ("TESTED ON REAL HARDWARE", [
                "3000 rows ~ 37.5 cm - continuous OK",
                "8000 rows ~ 1 m - offline render OK",
                "IrfanView A4 \"Best fit\" - 1000 rows 1:1",
                "Win 11: Out-Printer -> spool -> BLE -> paper",
            ]),
            ("COMPATIBLE PRINTERS", [
                "FunPrint MX06 / FunPrint Mini (tested)",
                "BLE service 0000ae30 / write 0000ae01",
                "any 58 mm cat printer with 0x51 0x78",
            ]),
        ],
        "sections3": [
            ("LIKE IT? SEND A BONUS", [
                "Revolut: revolut.me/kpacu500",
                "Binance Pay: QR on the site",
                "Sponsoring unlocks nothing - everything",
                "is already unlocked. It only makes the",
                "author smile and the printer print",
                "one more receipt.",
            ]),
        ],
        "wink": "Your phone app is officially unemployed.",
        "foot": "MIT - free - open source",
    },
    "bg": {
        "file": "promo-banner-long-bg.png",
        "head": ["ПЕЧАТ ОТ ВСЯКА WINDOWS ПРОГРАМА", "към FunPrint MX06 / Mini - 58 mm BLE"],
        "sections": [
            ("КАК РАБОТИ", [
                "1. Ctrl+P в Word, Notepad, IrfanView...",
                "2. Избираш принтера \"FunPrint MX06\"",
                "3. bridge.py -> Ghostscript -> BLE",
                "4. Хартията излиза. Това е всичко.",
            ]),
            ("КАКВО ПОЛУЧАВАШ", [
                "384 точки / 203 dpi, 1-bit",
                "безкрайна хартия - всякаква дължина",
                "IrfanView / снимки 1:1",
                "без приложение на телефона и без драйвер",
                "MIT лиценз - безплатно завинаги",
            ]),
        ],
        "url": ["vladi500k.github.io", "/FunPrint/bg"],
        "repo": "github.com/vladi500k/FunPrint",
        "sections2": [
            ("ОПИТАЙ (3 КОМАНДИ)", [
                "git clone https://github.com/vladi500k/FunPrint.git",
                "powershell -File .\\install.ps1",
                "Start_FunPrint.bat",
            ]),
            ("ЗАЩО ТИ ТРЯБВА", [
                "Защото \"първо качи файла на телефона\"",
                "не е начин на печат.",
                "Приложението на телефона вече е безработно.",
            ]),
            ("БЪРЗИ ВЪПРОСИ", [
                "В: Драйвери?  О: Не. Порт към PS файл.",
                "В: Приложение?  О: Не. BLE директно.",
                "В: Лимит на дължина?  О: Няма. Безкрайна.",
                "В: Цена?  О: MIT. Безплатно завинаги.",
            ]),
            ("ТЕСТВАНО НА РЕАЛЕН ХАРДУЕР", [
                "3000 реда ~ 37.5 cm - непрекъснат OK",
                "8000 реда ~ 1 m - офлайн рендер OK",
                "IrfanView A4 \"Best fit\" - 1000 реда 1:1",
                "Win 11: Out-Printer -> spool -> BLE -> хартия",
            ]),
            ("СЪВМЕСТИМИ ПРИНТЕРИ", [
                "FunPrint MX06 / FunPrint Mini (тестван)",
                "BLE service 0000ae30 / write 0000ae01",
                "всеки 58 mm cat printer с 0x51 0x78",
            ]),
        ],
        "sections3": [
            ("ХАРЕСА ЛИ ТЕ? ПРАТИ БОНУС", [
                "Revolut: revolut.me/kpacu500",
                "Binance Pay: QR код на сайта",
                "Спонсорството не отключва нищо -",
                "всичко вече е отключено. То просто",
                "кара автора да се усмихне, а принтера -",
                "да отпечата още един касов бон.",
            ]),
        ],
        "wink": "Приложението на телефона вече е безработно.",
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


def fit(d, txt, name, size, max_w=W - 32):
    """Largest font (<= size) whose line fits into the 384-dot width."""
    f = font(name, size)
    while size > 11 and d.textbbox((0, 0), txt, font=f)[2] > max_w:
        size -= 1
        f = font(name, size)
    return f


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


def dashed(d, y, x0=18, x1=W - 18, dash=7, gap=5, width=2, fill=0):
    x = x0
    while x < x1:
        d.line((x, y, min(x + dash, x1), y), fill=fill, width=width)
        x += dash + gap


URL_TEXT = {
    "en": {
        "file": "promo-banner-url.png",
        "lines": ["VLADI500K.", "GITHUB.IO", "/FUNPRINT"],
        "sub": "PRINT FROM ANY WINDOWS APP",
        "foot": "MIT - free - open source",
        "blocks": 10,
    },
    "bg": {
        "file": "promo-banner-url-bg.png",
        "lines": ["VLADI500K.", "GITHUB.IO", "/FUNPRINT", "/BG"],
        "sub": "ПЕЧАТ ОТ ВСЯКА WINDOWS ПРОГРАМА",
        "foot": "MIT - безплатно - open source",
        "blocks": 8,
    },
}


def make_url_banner(lang, url=None, target_h=3200):
    """Long banner that is ONLY the URL, in huge uppercase letters, alternating black/white blocks."""
    t = URL_TEXT[lang]
    lines = list(t["lines"])
    if url:
        host = url.split("//")[-1].strip("/").upper()
        head, _, path = host.partition("/")
        dot = head.rfind(".")
        lines = [head[: dot + 1], head[dot + 1:]] + (["/" + path] if path else [])

    img = Image.new("L", (W, 4400), 255)
    d = ImageDraw.Draw(img)

    band_h = 96
    d.rectangle((0, 0, W - 1, band_h - 1), fill=0)
    centered_band(d, "FunPrintBridge", font("segoeuib.ttf", 44), band_h)

    y = band_h + 22
    centered(d, t["sub"], fit(d, t["sub"], "segoeuib.ttf", 22), y)
    y += 34
    dashed(d, y)
    y += 24

    line_h = 84
    pad = 22
    for i in range(t["blocks"]):
        black = i % 2 == 0
        bh = len(lines) * line_h + pad * 2
        d.rectangle((0, y, W - 1, y + bh - 1), fill=0 if black else 255)
        yy = y + pad
        for ln in lines:
            f = fit(d, ln, "segoeuib.ttf", 80, W - 22)
            centered(d, ln, f, yy, fill=255 if black else 0)
            yy += line_h
        y += bh

    dashed(d, y + 20)
    y += 40
    centered(d, t["foot"], fit(d, t["foot"], "segoeui.ttf", 18), y)
    y += 28

    bbox = img.point(lambda p: 255 if p < 245 else 0).getbbox()
    if bbox:
        img = img.crop(bbox)
    if target_h and abs(img.height - target_h) > 250:
        print(f"note: height {img.height} rows (~{img.height / 8:.0f} mm), target ~{target_h}")
    return save(img, t["file"])


def make_long_banner(lang, url=None, target_h=2700):
    """Long receipt-style banner: the URL in big letters, no QR code."""
    t = LONG_TEXT[lang]
    f_band = font("segoeuib.ttf", 44)

    url_lines = t["url"]
    if url:
        host = url.split("//")[-1].rstrip("/")
        url_lines = host.split("/", 1)
        if len(url_lines) == 2:
            url_lines[1] = "/" + url_lines[1]

    LINE = 36          # line height for list items
    GAP = 44           # blank space between sections
    BOX_H = 160        # URL block height
    img = Image.new("L", (W, 3600), 255)
    d = ImageDraw.Draw(img)

    band_h = 96
    d.rectangle((0, 0, W - 1, band_h - 1), fill=0)
    centered_band(d, "FunPrintBridge", f_band, band_h)

    def section(title, lines):
        nonlocal y
        centered(d, title, fit(d, title, "segoeuib.ttf", 21), y)
        y += LINE
        for ln in lines:
            centered(d, ln, fit(d, ln, "segoeui.ttf", 21), y)
            y += LINE
        y += 20
        dashed(d, y)
        y += GAP

    def url_block():
        nonlocal y
        d.rounded_rectangle((14, y, W - 15, y + BOX_H), radius=16, fill=0)
        centered(d, url_lines[0], fit(d, url_lines[0], "segoeuib.ttf", 32, W - 48), y + 14, fill=255)
        if len(url_lines) > 1:
            centered(d, url_lines[1], fit(d, url_lines[1], "segoeuib.ttf", 46, W - 48), y + 62, fill=255)
        y += BOX_H + 18
        centered(d, t["repo"], fit(d, t["repo"], "segoeui.ttf", 18), y)
        y += 28
        dashed(d, y)
        y += GAP

    y = band_h + 22
    centered(d, t["head"][0], fit(d, t["head"][0], "segoeuib.ttf", 26), y)
    y += 38
    centered(d, t["head"][1], fit(d, t["head"][1], "segoeui.ttf", 18), y)
    y += 30
    dashed(d, y)
    y += 30

    for title, lines in t["sections"]:
        section(title, lines)
    url_block()
    for title, lines in t["sections2"]:
        section(title, lines)
    url_block()
    for title, lines in t["sections3"]:
        section(title, lines)
    url_block()

    centered(d, t["wink"], fit(d, t["wink"], "segoeuib.ttf", 18), y)
    y += 30
    centered(d, t["foot"], fit(d, t["foot"], "segoeui.ttf", 16), y)
    y += 26

    bbox = img.point(lambda p: 255 if p < 245 else 0).getbbox()
    if bbox:
        img = img.crop(bbox)
    # sanity: no line may be clipped by the print head edges (band is full width on purpose)
    pixels = img.load()
    clipped = [yy for yy in range(band_h, img.height)
               if any(pixels[x, yy] == 0 for x in (0, 1, W - 2, W - 1))]
    if clipped:
        print(f"WARNING: {len(clipped)} rows touch the 1-dot edges (clipped text?) - first rows {clipped[:5]}")
    if target_h and abs(img.height - target_h) > 150:
        print(f"note: height {img.height} rows (~{img.height / 8:.0f} mm), target ~{target_h}")
    return save(img, t["file"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="FunPrintBridge promo banners (384 dots)")
    ap.add_argument("--lang", choices=("en", "bg", "both"), default="both")
    ap.add_argument("--style", choices=("qr", "long", "url", "both", "all"), default="both",
                    help="qr = square banner with QR code, long = long receipt, "
                         "url = long banner with only the URL in huge letters, both = qr+long, all = everything")
    ap.add_argument("--url", help="override the QR target / the URL text")
    args = ap.parse_args()
    os.makedirs(PHOTOS, exist_ok=True)
    langs = ("en", "bg") if args.lang == "both" else (args.lang,)
    for lang in langs:
        if args.style in ("qr", "both", "all"):
            make_banner(lang, args.url)
        if args.style in ("long", "both", "all"):
            make_long_banner(lang, args.url)
        if args.style in ("url", "all"):
            make_url_banner(lang, args.url)
