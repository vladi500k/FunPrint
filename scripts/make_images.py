"""Generate documentation images for FunPrintBridge (spec card + test pattern preview)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS = os.path.join(ROOT, "photos")
os.makedirs(PHOTOS, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG = r"C:\Windows\Fonts\arial.ttf"


def load(size, bold=False):
    p = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.load_default()


def spec_card():
    W, H = 1600, 900
    img = Image.new("RGB", (W, H), (16, 18, 26))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 96), fill=(28, 32, 48))
    d.text((48, 26), "FunPrintBridge", font=load(44, True), fill=(255, 255, 255))
    d.text((560, 44), "MX06 / FunPrint Mini - Windows BLE thermal bridge",
           font=load(24), fill=(160, 180, 220))

    rows = [
        ("Printer", "FunPrint MX06 (FunPrint Mini), 58mm BLE thermal"),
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
    y = 140
    for k, v in rows:
        d.text((64, y), k, font=load(26, True), fill=(120, 200, 255))
        d.text((360, y), v, font=load(26), fill=(235, 238, 245))
        y += 64

    d.text((64, H - 64), "github.com/<USER>/FunPrintBridge  |  MIT License",
           font=load(22), fill=(130, 140, 165))
    out = os.path.join(PHOTOS, "spec-card.png")
    img.save(out)
    print("saved:", out)


def test_pattern():
    W, H = 384, 240
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)
    d.text((8, 6), "FunPrintBridge TEST", fill=0)
    d.text((8, 24), "MX06 - 384 dots - 58mm", fill=0)
    for y in range(48, H, 36):
        d.line((0, y, W - 1, y), fill=0, width=1)
        d.text((8, y + 4), f"row {y}", fill=0)
    out = os.path.join(PHOTOS, "test-pattern.png")
    img.save(out)
    print("saved:", out)


if __name__ == "__main__":
    spec_card()
    test_pattern()
