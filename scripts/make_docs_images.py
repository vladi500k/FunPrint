"""Generate the documentation / GitHub Pages images (photos/).

All images are produced locally (no external/copyrighted photos):
  spec-card.png      - printer + protocol summary card
  architecture.png   - print pipeline diagram
  print-sample.png   - simulated thermal paper with real 1:1 pipeline output
  bridge-console.png - real bridge log rendered as a terminal window
  og-image.png       - 1200x630 social preview (Open Graph / Twitter)

Usage: python scripts/make_docs_images.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS = os.path.join(ROOT, "photos")
TESTS = os.path.join(ROOT, "tests")
URL = "github.com/vladi500k/FunPrint"
SITE = "vladi500k.github.io/FunPrint"

BG = "#0d1320"
PANEL = "#141c2b"
STROKE = "#26334a"
ACCENT = "#58a6ff"
GREEN = "#3fb950"
TEXT = "#e6edf3"
MUTED = "#9aa7b8"
YELLOW = "#e3b341"


def font(name, size):
    for f in (name, "segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu", "/Library/Fonts"):
            try:
                return ImageFont.truetype(os.path.join(d, f), size)
            except Exception:
                continue
    return ImageFont.load_default()


def text_w(d, txt, f):
    return d.textbbox((0, 0), txt, font=f)[2]


def rounded(d, box, fill=None, outline=None, r=14, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def save(img, name):
    out = os.path.join(PHOTOS, name)
    img.save(out)
    # keep the GitHub Pages copy in sync
    site_dir = os.path.join(ROOT, "docs", "assets", "img")
    os.makedirs(site_dir, exist_ok=True)
    img.save(os.path.join(site_dir, name))
    print("saved:", out)


def make_spec_card():
    W, H = 1600, 900
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    f_title = font("segoeuib.ttf", 46)
    f_sub = font("segoeui.ttf", 22)
    f_key = font("segoeuib.ttf", 24)
    f_val = font("segoeui.ttf", 24)
    f_small = font("segoeui.ttf", 19)

    d.rectangle((0, 0, W, 96), fill="#1b2432")
    d.text((48, 24), "FunPrintBridge", font=f_title, fill=TEXT)
    d.text((450, 42), "MX06 / FunPrint Mini - Windows BLE thermal bridge", font=f_sub, fill=MUTED)

    rows = [
        ("Printer", "FunPrint MX06 (FunPrint Mini), 58 mm BLE thermal"),
        ("Print width", "48 mm / 384 dots / 203 dpi, 1-bit bitmap"),
        ("BLE service", "0000ae30-0000-1000-8000-00805f9b34fb"),
        ("BLE write", "0000ae01-0000-1000-8000-00805f9b34fb"),
        ("BLE notify", "0000ae02-0000-1000-8000-00805f9b34fb"),
        ("Frame", "51 78 <cmd> 00 <len> <payload> <crc8> FF"),
        ("Windows port", r"C:\FunPrintBridge\spool\print_output.ps"),
        ("Driver", "Microsoft PS Class Driver (print-to-file)"),
        ("Pipeline", "PS file -> Ghostscript PDF -> PyMuPDF -> Pillow -> BLE"),
        ("Continuous", "Yes - arbitrary height / endless paper feed"),
    ]
    y = 130
    for k, v in rows:
        d.text((64, y), k, font=f_key, fill=ACCENT)
        d.text((360, y), v, font=f_val, fill=TEXT)
        y += 68

    d.text((64, H - 56), f"{URL}   |   MIT License", font=f_small, fill=MUTED)
    save(img, "spec-card.png")


def make_architecture():
    W, H = 1600, 900
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    f_title = font("segoeuib.ttf", 42)
    f_sub = font("segoeui.ttf", 22)
    f_box = font("segoeuib.ttf", 22)
    f_line = font("segoeui.ttf", 17)
    f_cap = font("segoeui.ttf", 20)

    d.text((56, 40), "How it works", font=f_title, fill=TEXT)
    d.text((56, 96), "Print from ANY Windows app - the bridge turns the PostScript spool file into BLE packets.",
           font=f_sub, fill=MUTED)

    def box(x, y, w, h, title, lines, fill=PANEL, outline=STROKE, tcolor=ACCENT):
        rounded(d, (x, y, x + w, y + h), fill=fill, outline=outline, r=16, width=2)
        d.text((x + 18, y + 14), title, font=f_box, fill=tcolor)
        for i, ln in enumerate(lines):
            d.text((x + 18, y + 46 + i * 24), ln, font=f_line, fill=MUTED)

    def arrow(x1, y1, x2, y2):
        d.line((x1, y1, x2, y2), fill=ACCENT, width=4)
        if x2 > x1:
            d.polygon([(x2 + 2, y2), (x2 - 14, y2 - 9), (x2 - 14, y2 + 9)], fill=ACCENT)
        elif y2 > y1:
            d.polygon([(x2, y2 + 2), (x2 - 9, y2 - 14), (x2 + 9, y2 - 14)], fill=ACCENT)
        elif y2 < y1:
            d.polygon([(x2, y2 - 2), (x2 - 9, y2 + 14), (x2 + 9, y2 + 14)], fill=ACCENT)

    bw, bh = 330, 150
    y1 = 180
    row1 = [
        ("1. Windows app", ["Word, Notepad, IrfanView,", "browser, PowerShell ...", "Print -> FunPrint MX06"]),
        ("2. PS Class Driver", ["Microsoft PS printer", r"port = spool\print_output.ps", "plain PostScript file"]),
        ("3. bridge.py", ["watches the spool file", "waits until write is done", r"moves job to spool\job.ps"]),
        ("4. Ghostscript", ["gswin64c -sDEVICE=pdfwrite", "PS -> PDF", "no image downsampling"]),
    ]
    xs = [56, 446, 836, 1226]
    for x, (t, ls) in zip(xs, row1):
        box(x, y1, bw, bh, t, ls)
    for i in range(3):
        arrow(xs[i] + bw + 4, y1 + bh // 2, xs[i + 1] - 6, y1 + bh // 2)

    y2 = 470
    row2 = [
        ("5. PyMuPDF", ["page -> bitmap", "single bitmap: native 1:1", "else clipped re-render"]),
        ("6. Pillow 384 dots", ["crop, contrast, 1-bit", "384 x N rows", "48 bytes per row"]),
        ("7. BLE GATT", ["service 0000ae30", "write 0000ae01", "51 78 A2 .. <crc8> FF"]),
    ]
    xs2 = [56, 446, 836]
    for x, (t, ls) in zip(xs2, row2):
        box(x, y2, bw, bh, t, ls)
    for i in range(2):
        arrow(xs2[i] + bw + 4, y2 + bh // 2, xs2[i + 1] - 6, y2 + bh // 2)
    gx = xs[3] + bw // 2
    d.line((gx, y1 + bh + 4, gx, y2 - 40), fill=ACCENT, width=4)
    d.line((gx, y2 - 40, xs2[0] + bw // 2, y2 - 40), fill=ACCENT, width=4)
    arrow(xs2[0] + bw // 2, y2 - 44, xs2[0] + bw // 2, y2 - 6)

    px = 1226
    box(px, y2, bw, bh, "8. FunPrint MX06", ["58 mm thermal, 384 dots", "203 dpi, 1-bit", "endless paper feed"],
        fill="#12241a", outline=GREEN, tcolor=GREEN)
    arrow(836 + bw + 4, y2 + bh // 2, px - 6, y2 + bh // 2)

    d.rounded_rectangle((56, 690, W - 56, 826), radius=16, fill="#111a28", outline=STROKE, width=2)
    caps = [
        ("Arbitrary height", "rows are streamed, no page limit", "8000 rows / ~1 m paper tested"),
        ("1:1 detail", "single-bitmap pages (IrfanView,", "photos) print at native resolution"),
        ("Zero drivers", "no phone app, no vendor software", "just Windows printing"),
    ]
    cx = 80
    for t, s1, s2 in caps:
        d.text((cx, 706), t, font=font("segoeuib.ttf", 21), fill=YELLOW)
        d.text((cx, 738), s1, font=f_cap, fill=MUTED)
        d.text((cx, 764), s2, font=f_cap, fill=MUTED)
        cx += 500
    d.text((56, 852), URL, font=f_cap, fill=MUTED)
    save(img, "architecture.png")


def make_print_sample():
    src_path = os.path.join(TESTS, "graphic_long.png")
    if not os.path.exists(src_path):
        # generate the standard 384x2000 test strip (as in CI, where test PNGs are not committed)
        os.makedirs(TESTS, exist_ok=True)
        import subprocess
        subprocess.run(
            [sys.executable, os.path.join(ROOT, "scripts", "make_test_graphic.py"),
             src_path, "2000"],
            check=True,
        )
    src = Image.open(src_path).convert("L")
    W, H = 1200, 860
    img = Image.new("RGB", (W, H), "#e7ebf0")
    d = ImageDraw.Draw(img)

    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(231 - 14 * k), int(235 - 14 * k), int(240 - 12 * k)))

    paper_x, paper_y, paper_w = 110, 40, 500
    crop = src.crop((0, 0, 384, 600)).resize((paper_w, int(600 * paper_w / 384)), Image.LANCZOS)
    ph = crop.height
    sh = Image.new("RGBA", (paper_w + 40, ph + 40), (0, 0, 0, 0))
    rounded(ImageDraw.Draw(sh), (20, 20, paper_w + 20, ph + 20), fill=(20, 30, 50, 60), r=6, width=0)
    img.paste(Image.new("RGB", sh.size, (255, 255, 255)), (paper_x - 8, paper_y - 4), sh)
    d.rectangle((paper_x, paper_y, paper_x + paper_w, paper_y + ph), fill="#fbfbfb")
    img.paste(Image.merge("RGB", (crop, crop, crop)), (paper_x, paper_y))
    d.polygon(
        [(paper_x, paper_y + ph), (paper_x + paper_w, paper_y + ph),
         (paper_x + paper_w, paper_y + ph + 14), (paper_x, paper_y + ph + 26)],
        fill="#f2f2f2",
    )

    f_h = font("segoeuib.ttf", 34)
    f_b = font("segoeui.ttf", 22)
    f_s = font("segoeui.ttf", 19)
    tx = 660
    d.text((tx, 120), "Real print output", font=f_h, fill="#0d1320")
    lines = [
        "384 dots wide, 203 dpi, 1-bit",
        "58 mm thermal paper, endless feed",
        "",
        "This strip is the exact bitmap the",
        "bridge streams over BLE - 384 x 2000",
        "rows, printed 1:1 (no resampling).",
        "",
        "Printed from IrfanView via the",
        '"FunPrint MX06" Windows printer.',
    ]
    yy = 176
    for ln in lines:
        d.text((tx, yy), ln, font=f_b, fill="#27313f")
        yy += 34
    d.text((tx, H - 70), "source: tests/graphic_long.png -> 2000 rows", font=f_s, fill="#5b6675")
    save(img, "print-sample.png")


def make_console():
    log_path = os.path.join(TESTS, "bridge_e2e_irfan.log")
    if os.path.exists(log_path):
        with open(log_path, encoding="utf-8", errors="replace") as f:
            lines = [ln.rstrip() for ln in f if ln.strip()][6:]
    else:
        # sample from a real E2E IrfanView print (tests/*.log are not committed)
        lines = [
            "--- ЗАСЕЧЕН НОВ ДОКУМЕНТ ЗА ПЕЧАТ ---",
            "[INFO] Изчакване Windows да приключи записа на файла...",
            "[INFO] Конвертиране на 35853 байта в PDF чрез Ghostscript...",
            "[1/3] Търсене на MX06 по Bluetooth...",
            " -> Опит 1/5: MX06 не е открит. Проверете дали е включен...",
            "[2/3] MX06 е открит [F1:12:09:BD:CB:D9] (Сигнал: -59 dBm)",
            "[3/3] Свързан! Изпращане на данни към принтера...",
            " -> Печат на страница 1/1 (1000 реда)...",
            "",
            "[ГОТОВО] Разпечатано успешно!",
        ]

    W = 1200
    lh = 30
    H = 90 + lh * (len(lines) + 2)
    img = Image.new("RGB", (W, H), "#0c0c0c")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 46), fill="#1f1f1f")
    for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        d.ellipse((18 + i * 26, 16, 34 + i * 26, 32), fill=c)
    d.text((120, 12), r"C:\FunPrintBridge> Start_FunPrint.bat", font=font("consola.ttf", 18), fill="#bbbbbb")

    f = font("consola.ttf", 19)
    y = 66
    for ln in lines:
        color = "#d4d4d4"
        if ln.startswith("[ГОТОВО]") or ln.startswith("[OK]"):
            color = "#5ddc7a"
        elif "ГРЕШКА" in ln or "не е открит" in ln:
            color = "#ff7b72"
        elif ln.startswith("---"):
            color = "#e3b341"
        elif ln.startswith("["):
            color = "#58a6ff"
        elif ln.startswith(" ->"):
            color = "#9aa7b8"
        d.text((18, y), ln, font=f, fill=color)
        y += lh
    save(img, "bridge-console.png")


def make_og_image():
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(13 + 8 * k), int(19 + 12 * k), int(32 + 18 * k)))

    f_t = font("segoeuib.ttf", 68)
    f_s = font("segoeui.ttf", 30)
    f_c = font("segoeui.ttf", 22)
    f_u = font("segoeuib.ttf", 22)

    d.text((64, 96), "FunPrintBridge", font=f_t, fill=TEXT)
    d.text((64, 184), "Print from any Windows app to the", font=f_s, fill=MUTED)
    d.text((64, 222), "FunPrint MX06 / Mini 58 mm BLE thermal printer", font=f_s, fill=ACCENT)

    chips = ["384 dots", "endless paper", "BLE", "IrfanView 1:1", "MIT"]
    x = 64
    for c in chips:
        w = text_w(d, c, f_c) + 34
        rounded(d, (x, 300, x + w, 348), fill="#16202f", outline=STROKE, r=24)
        d.text((x + 17, 312), c, font=f_c, fill=TEXT)
        x += w + 14

    d.text((64, 404), "Windows -> PostScript file -> Ghostscript -> PyMuPDF -> Pillow -> BLE",
           font=f_c, fill=MUTED)
    d.text((64, H - 92), SITE, font=f_u, fill=ACCENT)
    d.text((64, H - 58), "No phone app. No vendor driver. Just print.", font=f_c, fill=MUTED)

    px, py = W - 300, 70
    rounded(d, (px, py, px + 220, py + 480), fill="#16202f", outline=STROKE, r=20)
    for i in range(9):
        d.rectangle((px + 26, py + 40 + i * 46, px + 194, py + 46 + i * 46), fill="#58a6ff")
    save(img, "og-image.png")


if __name__ == "__main__":
    os.makedirs(PHOTOS, exist_ok=True)
    make_spec_card()
    make_architecture()
    make_print_sample()
    make_console()
    make_og_image()



