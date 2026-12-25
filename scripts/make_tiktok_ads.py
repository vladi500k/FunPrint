"""Render vertical 1080x1920 TikTok / Reels ad clips from the project's OWN assets.

No third-party footage is used or downloaded: every frame is drawn locally from
the images in photos/ (promo banners, print sample, console log, marketplace
photos) plus text, so the clips are original content that can be uploaded to
TikTok directly. Sound is not baked in - add a trending track in the TikTok app.

Output: promo/tiktok/*.mp4  (H.264, 1080x1920, 30 fps, yuv420p)
        promo/video-captions.md  (title + caption + hashtags per clip)

Requires: pillow, segno (QR), imageio-ffmpeg
Usage:
    python scripts/make_tiktok_ads.py            # all clips
    python scripts/make_tiktok_ads.py --only 1   # one clip
"""
import argparse
import io
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS = os.path.join(ROOT, "photos")
OUT = os.path.join(ROOT, "promo", "tiktok")
W, H, FPS = 1080, 1920, 30

BG_TOP = (15, 22, 38)
BG_BOT = (8, 12, 22)
TEXT = (230, 237, 243)
MUTED = (154, 167, 184)
ACCENT = (88, 166, 255)
GREEN = (63, 185, 80)
YELLOW = (227, 179, 65)
DARK = (6, 10, 18)

URL_EN = "vladi500k.github.io/FunPrint"
URL_BG = "vladi500k.github.io/FunPrint/bg"
QR_EN = "https://vladi500k.github.io/FunPrint/"
QR_BG = "https://vladi500k.github.io/FunPrint/bg/"


def font(bold, size):
    names = ("segoeuib.ttf", "arialbd.ttf") if bold else ("segoeui.ttf", "arial.ttf")
    for name in names:
        for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu", "/Library/Fonts"):
            try:
                return ImageFont.truetype(os.path.join(d, name), size)
            except Exception:
                continue
    return ImageFont.load_default()


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def fade(t, start, end, fin=0.35, fout=0.35):
    """alpha 0..1 for something visible between start..end seconds"""
    if t < start or t > end:
        return 0.0
    return min(ease((t - start) / fin), ease((end - t) / fout))


_BG = {}


def background():
    if "bg" not in _BG:
        img = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(img)
        for y in range(H):
            k = y / H
            d.line((0, y, W, y), fill=(int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * k),
                                       int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * k),
                                       int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * k)))
        for gy in range(40, H, 96):
            for gx in range(40, W, 96):
                d.point((gx, gy), fill=(30, 42, 62))
        _BG["bg"] = img
    return _BG["bg"]


def fit(text, bold, size, max_w):
    f = font(bold, size)
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    while size > 20 and d.textbbox((0, 0), text, font=f)[2] > max_w:
        size -= 2
        f = font(bold, size)
    return f


def wrap(text, f, max_w):
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    lines, cur = [], ""
    for w in text.split():
        probe = (cur + " " + w).strip()
        if d.textbbox((0, 0), probe, font=f)[2] <= max_w or not cur:
            cur = probe
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def caption(img, text, t, start, end, y=1330, size=82, color=TEXT, accent=True):
    """Centered caption on a translucent dark panel, fades in/out."""
    a = fade(t, start, end)
    if a <= 0.01:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = fit(text, True, size, W - 120)
    lines = wrap(text, f, W - 140)
    line_h = int(size * 1.22)
    block_h = line_h * len(lines)
    pad = 44
    top = y - block_h // 2 - pad
    d.rounded_rectangle((50, top, W - 50, top + block_h + pad * 2), radius=44,
                        fill=(DARK[0], DARK[1], DARK[2], int(215 * a)))
    yy = top + pad + int((1 - a) * 40)
    for ln in lines:
        w = d.textbbox((0, 0), ln, font=f)[2]
        d.text(((W - w) // 2, yy), ln, font=f, fill=color + (int(255 * a),))
        yy += line_h
    if accent:
        by = top + block_h + pad * 2 - 14
        d.rounded_rectangle((W // 2 - 90, by, W // 2 + 90, by + 8), radius=4,
                            fill=ACCENT + (int(255 * a),))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))


def wordmark(img):
    d = ImageDraw.Draw(img)
    f1 = font(True, 62)
    f2 = font(False, 30)
    w1 = d.textbbox((0, 0), "FunPrint", font=f1)[2]
    w2 = d.textbbox((0, 0), "Bridge", font=f1)[2]
    x = (W - w1 - w2) // 2
    d.text((x, 70), "FunPrint", font=f1, fill=TEXT)
    d.text((x + w1, 70), "Bridge", font=f1, fill=ACCENT)
    sub = "58 mm BLE thermal printer - Windows print bridge"
    ws = d.textbbox((0, 0), sub, font=f2)[2]
    d.text(((W - ws) // 2, 150), sub, font=f2, fill=MUTED)


_QR = {}


def qr_png(url, box=420):
    if url not in _QR:
        import segno

        qr = segno.make(url, error="m")
        buf = io.BytesIO()
        qr.save(buf, kind="png", scale=10, border=3, dark="#000000", light="#ffffff")
        buf.seek(0)
        _QR[url] = Image.open(buf).convert("RGB").resize((box, box), Image.NEAREST)
    return _QR[url]


def photo(name, width):
    im = Image.open(os.path.join(PHOTOS, name)).convert("RGB")
    return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)


def card(img, im, y, border=6, radius=36):
    """Paste an image as a rounded card with an accent border; returns bottom y."""
    x = (W - im.width) // 2
    mask = Image.new("L", (im.width + border * 2, im.height + border * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), radius=radius, fill=255)
    frame = Image.new("RGB", mask.size, ACCENT)
    frame.paste(im, (border, border))
    img.paste(frame, (x - border, y - border), mask)
    return y + im.height + border


def endcard(img, url_text, qr_url, t, start, github="github.com/vladi500k/FunPrint",
            sub="MIT - free - open source"):
    """Final card: dark overlay + QR + big URL."""
    if t < start:
        return
    a = ease((t - start) / 0.45)
    if a <= 0.01:
        return
    layer = Image.new("RGBA", (W, H), (DARK[0], DARK[1], DARK[2], int(255 * a)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    q = qr_png(qr_url, 420)
    qy = 430 + int((1 - a) * 30)
    img.paste(q, ((W - q.width) // 2, qy))
    d = ImageDraw.Draw(img)
    f_u = fit(url_text, True, 76, W - 110)
    w = d.textbbox((0, 0), url_text, font=f_u)[2]
    d.text(((W - w) // 2, qy + 460), url_text, font=f_u, fill=TEXT)
    f_g = font(False, 36)
    wg = d.textbbox((0, 0), github, font=f_g)[2]
    d.text(((W - wg) // 2, qy + 556), github, font=f_g, fill=MUTED)
    f_s = font(True, 34)
    ws = d.textbbox((0, 0), sub, font=f_s)[2]
    d.text(((W - ws) // 2, qy + 614), sub, font=f_s, fill=GREEN)


def render(name, seconds, frame_fn):
    """Encode frame_fn(t) -> PIL RGB for `seconds` at FPS into promo/tiktok/name."""
    import imageio_ffmpeg

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    w = imageio_ffmpeg.write_frames(
        path, size=(W, H), fps=FPS, codec="libx264",
        pix_fmt_in="rgb24", pix_fmt_out="yuv420p", macro_block_size=1,
        output_params=["-crf", "21", "-preset", "veryfast", "-movflags", "+faststart"],
    )
    w.send(None)
    n = int(seconds * FPS)
    for i in range(n):
        w.send(frame_fn(i / FPS).tobytes())
    w.close()
    print(f"saved: {path}  ({seconds:.1f}s, {os.path.getsize(path) // 1024} KB)")
    return path


SLOT_Y, SLOT_H = 250, 56
FEED_TOP = SLOT_Y + SLOT_H


def feed_frame(img, strip, offset, slot_y=SLOT_Y):
    """Paste the paper strip below the printer slot (at slot_y), scrolled by `offset` px."""
    top = slot_y + SLOT_H
    x = (W - strip.width) // 2
    h = H - top
    if h <= 0:
        return
    crop = strip.crop((0, offset, strip.width, min(strip.height, offset + h)))
    d = ImageDraw.Draw(img)
    # printer slot: dark bar with a metal lip and a hot edge
    d.rectangle((0, slot_y, W, top), fill=(18, 24, 36))
    d.rectangle((0, slot_y, W, slot_y + 6), fill=(38, 48, 66))
    d.rectangle((0, top - 6, W, top), fill=(70, 84, 104))
    # paper shadow / edge
    d.rectangle((x - 14, top, x, H), fill=(5, 8, 14))
    d.rectangle((x + strip.width, top, x + strip.width + 14, H), fill=(5, 8, 14))
    img.paste(crop, (x, top))


def clip_receipt_scroll(lang="en"):
    """10 s: the long promo banner scrolling out of the printer, 4 captions, URL card."""
    en = lang == "en"
    caps = [
        ("Ctrl+P in Word, Notepad, IrfanView..." if en else "Ctrl+P в Word, Notepad, IrfanView...", 0.2, 2.4),
        ("...to a 58 mm Bluetooth printer" if en else "...към 58 mm Bluetooth принтер", 2.2, 4.4),
        ("No phone app. No vendor driver." if en else "Без приложение. Без фирмен драйвер.", 4.2, 6.4),
        ("384 dots / 203 dpi - endless paper" if en else "384 точки / 203 dpi - безкрайна хартия", 6.2, 8.2),
    ]
    strip = photo("promo-banner-long.png" if en else "promo-banner-long-bg.png", 640)
    url = URL_EN if en else URL_BG
    qr = QR_EN if en else QR_BG

    def frame(t):
        img = background().copy()
        wordmark(img)
        offset = int(ease(t / 8.4) * 2450)
        feed_frame(img, strip, offset)
        for text, a, b in caps:
            caption(img, text, t, a, b, y=1500, size=76)
        endcard(img, url, qr, t, 8.3)
        return img

    return render(f"01-receipt-scroll-{lang}.mp4", 10.2, frame)


def clip_phone_unemployed(lang="en"):
    """8 s: funny hook - the phone app is unemployed, then the QR banner prints out."""
    en = lang == "en"
    hook = ("Your printer's phone app is officially unemployed."
            if en else "Приложението на телефона вече е безработно.")
    dev = photo("marketplace/mx06-shop-4.jpg", 700)
    strip = photo("promo-banner.png" if en else "promo-banner-bg.png", 620)
    url = URL_EN if en else URL_BG
    qr = QR_EN if en else QR_BG

    def frame(t):
        img = background().copy()
        wordmark(img)
        if t < 3.1:
            k = ease(t / 3.1)
            w = int(700 * (1.0 + 0.07 * k))
            im = dev.resize((w, int(dev.height * w / dev.width)), Image.LANCZOS)
            card(img, im, 470 - int(20 * k), radius=44)
        else:
            off = int(ease((t - 3.1) / 2.9) * 780)
            feed_frame(img, strip, off)
        caption(img, hook, t, 0.25, 3.0, y=1400, size=84)
        caption(img, "FunPrintBridge - print from Windows" if en else "FunPrintBridge - печат от Windows",
                t, 3.2, 5.9, y=1500, size=70)
        endcard(img, url, qr, t, 6.0)
        return img

    return render(f"02-phone-app-unemployed-{lang}.mp4", 8.0, frame)


TERM_LINES = {
    "en": [
        r'C:\FunPrintBridge> "Hello MX06" | Out-Printer -Name "FunPrint MX06"',
        "[1/3] scanning for MX06 over Bluetooth ...",
        "[2/3] MX06 found [F1:12:09:BD:CB:D9]  (RSSI -59 dBm)",
        "[3/3] connected - sending 1000 rows (384 dots, 1:1)",
        "[DONE] printed. No phone app, no vendor driver.",
    ],
    "bg": [
        r'C:\FunPrintBridge> "Здравей MX06" | Out-Printer -Name "FunPrint MX06"',
        "[1/3] търсене на MX06 по Bluetooth ...",
        "[2/3] MX06 е открит [F1:12:09:BD:CB:D9]  (-59 dBm)",
        "[3/3] свързан - изпращане на 1000 реда (384 точки, 1:1)",
        "[ГОТОВО] разпечатано. Без приложение, без драйвер.",
    ],
}


def mono_font(size):
    for p in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu"):
        for name in ("consola.ttf", "DejaVuSansMono.ttf"):
            try:
                return ImageFont.truetype(os.path.join(p, name), size)
            except Exception:
                continue
    return font(False, size)


def wrap_mono(text, f, max_w):
    """Wrap one log line at word boundaries; hard-split only a too-long token."""
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    if d.textbbox((0, 0), text, font=f)[2] <= max_w:
        return [text]
    out, cur = [], ""
    for word in text.split(" "):
        probe = word if not cur else cur + " " + word
        if d.textbbox((0, 0), probe, font=f)[2] <= max_w:
            cur = probe
            continue
        if cur:
            out.append(cur)
            cur = "  " + word
        else:
            cur = word
        while d.textbbox((0, 0), cur, font=f)[2] > max_w and len(cur) > 2:
            cut = len(cur) - 1
            while cut > 2 and d.textbbox((0, 0), cur[:cut], font=f)[2] > max_w:
                cut -= 1
            out.append(cur[:cut])
            cur = "  " + cur[cut:]
    if cur:
        out.append(cur)
    return out


def terminal(img, lang, t, t0=0.25, cps=55):
    """Terminal card with the bridge log being typed line by line."""
    lines = TERM_LINES[lang]
    d = ImageDraw.Draw(img)
    top, bottom = 300, 1090
    d.rounded_rectangle((56, top, W - 56, bottom), radius=28, fill=(10, 13, 20),
                        outline=(38, 48, 66), width=3)
    d.rectangle((58, top + 3, W - 58, top + 62), fill=(20, 26, 38))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((88 + i * 44, top + 24, 110 + i * 44, top + 46), fill=c)
    d.text((250, top + 20), r"C:\FunPrintBridge> bridge.py", font=font(False, 28), fill=MUTED)
    f = mono_font(30)
    y = top + 96
    typed = max(0.0, (t - t0) * cps)
    for i, ln in enumerate(lines):
        if typed <= 0:
            break
        shown = ln[: int(typed)]
        typed -= len(ln)
        color = GREEN if ln.startswith(("[DONE]", "[ГОТОВО]")) else TEXT
        if ln.startswith(("[1/3]", "[2/3]", "[3/3]")):
            color = ACCENT
        for chunk in wrap_mono(shown, f, W - 220):
            d.text((96, y), chunk, font=f, fill=color)
            y += 44
        if typed <= 0:
            if i < len(lines) - 1 and int(t * 4) % 2 == 0:
                d.rectangle((96, y - 34, 110, y - 6), fill=ACCENT)
            break
    return y


def clip_console(lang="en"):
    """9 s: the bridge log types itself, then a real-size receipt strip comes out below."""
    en = lang == "en"
    strip = photo("promo-banner-long.png" if en else "promo-banner-long-bg.png", 372)
    url = URL_EN if en else URL_BG
    qr = QR_EN if en else QR_BG

    def frame(t):
        img = background().copy()
        wordmark(img)
        terminal(img, lang, t, cps=62)
        if t > 3.9:
            off = int(ease((t - 3.9) / 2.9) * 1900)
            feed_frame(img, strip, off, slot_y=1104)
        endcard(img, url, qr, t, 7.0)
        return img

    return render(f"03-console-to-paper-{lang}.mp4", 9.0, frame)


CLIPS = {
    "1en": lambda: clip_receipt_scroll("en"),
    "1bg": lambda: clip_receipt_scroll("bg"),
    "2en": lambda: clip_phone_unemployed("en"),
    "2bg": lambda: clip_phone_unemployed("bg"),
    "3en": lambda: clip_console("en"),
    "3bg": lambda: clip_console("bg"),
}


def main():
    ap = argparse.ArgumentParser(description="FunPrintBridge vertical ad clips")
    ap.add_argument("--only", nargs="*", help="subset, e.g. --only 1en 2en")
    ap.add_argument("--no-captions", action="store_true", help="skip promo/video-captions.md")
    args = ap.parse_args()
    for k in (args.only or list(CLIPS)):
        CLIPS[k]()
    if not args.no_captions:
        write_captions_md()


CAPTIONS_MD = """# TikTok / Reels captions for the FunPrintBridge clips

Every clip is rendered locally by `scripts/make_tiktok_ads.py` from the project's own
images - no third-party footage, so the files are safe to upload. There is **no audio**:
add a trending sound in the TikTok app (sound is licensed there, and it keeps the clips reusable).

| File | Length | Hook | Sound idea |
|---|---|---|---|
| `tiktok/01-receipt-scroll-en.mp4` | 10 s | Ctrl+P in Word... to a 58 mm Bluetooth printer | ASMR / satisfying (paper, keyboard) |
| `tiktok/01-receipt-scroll-bg.mp4` | 10 s | BG version | ASMR / calm lo-fi |
| `tiktok/02-phone-app-unemployed-en.mp4` | 8 s | Your printer's phone app is officially unemployed | comedy / meme beat drop |
| `tiktok/02-phone-app-unemployed-bg.mp4` | 8 s | BG version | comedy / meme beat drop |
| `tiktok/03-console-to-paper-en.mp4` | 9 s | terminal log typing, then paper comes out | tech / synth |
| `tiktok/03-console-to-paper-bg.mp4` | 9 s | BG version | tech / synth |

## Ready-to-paste captions

**01 (EN)** - Print from Word, Notepad or IrfanView on a 58 mm Bluetooth thermal printer.
No phone app, no vendor driver, endless paper, 384 dots. Free & open source.
`#thermalprinter #catprinter #windows #opensource #printtok #mx06 #funprintbridge #tech`

**01 (BG)** - Печат от Word, Notepad или IrfanView на 58 mm Bluetooth термопринтер.
Без приложение на телефона, без драйвер, безкрайна хартия. Безплатно и open source.
`#термопринтер #принтер #windows #opensource #mx06 #funprintbridge #българия #технологии`

**02 (EN)** - Your printer's phone app is officially unemployed. FunPrintBridge prints from
Windows straight to the FunPrint MX06 over Bluetooth LE.
`#catprinter #thermalprinter #memecat #opensource #windows #funprintbridge`

**02 (BG)** - Приложението на телефона вече е безработно.
`#термопринтер #catprinter #мемета #opensource #funprintbridge`

**03 (EN)** - One command in Windows: spool file -> Ghostscript -> 384-dot bitmap -> BLE -> paper.
`#techtok #opensource #thermalprinter #devtok #catprinter #funprintbridge`

**03 (BG)** - Една команда от Windows и хартията излиза.
`#techtok #opensource #термопринтер #catprinter #funprintbridge`

## Notes for the upload

- Link in bio: `vladi500k.github.io/FunPrint` (TikTok captions do not allow clickable links).
- The QR code in each clip opens the site.
- Do **not** re-upload other creators' TikTok videos: reuse of someone else's clip (even cropped or
  with the watermark removed) is a copyright violation and gets the account banned. If you want a
  specific trend, recreate it with the clips above and the trending sound.
"""


def write_captions_md():
    md = os.path.join(ROOT, "promo", "video-captions.md")
    os.makedirs(os.path.dirname(md), exist_ok=True)
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write(CAPTIONS_MD)
    print("saved:", md)


if __name__ == "__main__":
    main()
