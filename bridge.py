import argparse
import asyncio
import glob
import os
import shutil
import subprocess
import sys
import time
from bleak import BleakClient, BleakScanner
from PIL import Image, ImageEnhance
import pymupdf

# Console/file output safety: never crash on Cyrillic under cp1252 redirection
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

__version__ = "1.5.0"

SPOOL_DIR = r"C:\FunPrintBridge\spool"
PS_PORT_FILE = os.path.join(SPOOL_DIR, "print_output.ps")
LOCK_FILE = os.path.join(SPOOL_DIR, "active.lock")
PRINTER_WIDTH = 384
MAX_RENDER_ZOOM = 16.0  # cap for re-rendering small/narrow PDF content
# Long strips (~1000+ rows) draw more current; if BLE drops with "Not connected"
# mid-print, slow the row feed or lower the print density (see docs/TROUBLESHOOTING.md).
ROW_DELAY = float(os.environ.get("FPB_ROW_DELAY", "0.025"))  # seconds between rows
DENSITY = int(os.environ.get("FPB_DENSITY", "0x45"), 0)  # AF 00 <density> heat energy

SERVICE_UUID = "0000ae30-0000-1000-8000-00805f9b34fb"
ADV_UUID = "0000af30-0000-1000-8000-00805f9b34fb"  # advertised UUID variant
CHAR_WRITE_UUID = "0000ae01-0000-1000-8000-00805f9b34fb"
CHAR_NOTIFY_UUID = "0000ae02-0000-1000-8000-00805f9b34fb"

def crc8(data):
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if (crc & 0x80) else (crc << 1) & 0xFF
    return crc

def pkt(cmd, payload):
    l = len(payload)
    return (
        bytes([0x51, 0x78, cmd, 0x00, l & 0xFF, (l >> 8) & 0xFF])
        + payload
        + bytes([crc8(payload), 0xFF])
    )

def find_gs():
    paths = glob.glob(r"C:\Program Files\gs\gs*\bin\gswin64c.exe")
    if not paths:
        paths = glob.glob(r"C:\Program Files (x86)\gs\gs*\bin\gswin32c.exe")
    return paths[0] if paths else shutil.which("gswin64c")

def is_file_ready(filepath):
    if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
        return False
    try:
        with open(filepath, "a"):
            pass
        return True
    except IOError:
        return False

def prep_img(img):
    gray = img.convert("L")
    bbox = gray.point(lambda p: 255 if p < 245 else 0).getbbox()
    if bbox:
        # exact content bbox -> exact aspect ratio (margins distorted narrow content)
        img = img.crop(bbox)

    w, h = img.size
    # Завъртане само за истински landscape изображения (снимки), не за
    # широки и ниски текстови блокове (иначе 1 ред текст става 3000+ реда).
    if w > h * 1.2 and h >= 120:
        print(" -> Отчетен Landscape режим -> завъртане на 90 градуса...")
        img = img.rotate(90, expand=True)

    w, h = img.size
    nh = max(1, int(h * (PRINTER_WIDTH / w)))
    img = (
        ImageEnhance.Contrast(
            img.resize((PRINTER_WIDTH, nh), Image.Resampling.LANCZOS).convert("L")
        )
        .enhance(1.5)
        .convert("1")
    )

    rows, px = [], img.load()
    for y in range(nh):
        rb = bytearray(PRINTER_WIDTH // 8)
        for x in range(PRINTER_WIDTH):
            if px[x, y] == 0:
                rb[x // 8] |= 1 << (x % 8)
        rows.append(bytes(rb))
    return rows

async def find_mx06():
    print("[1/3] Търсене на MX06 по Bluetooth...")
    for i in range(1, 6):
        devs = await BleakScanner.discover(timeout=3.5, return_adv=True)
        for addr, (d, adv) in devs.items():
            name = (d.name or adv.local_name or "").upper()
            uuids = [u.lower() for u in (adv.service_uuids or [])]
            if "MX06" in name or SERVICE_UUID in uuids or ADV_UUID in uuids:
                print(
                    f"[2/3] MX06 е открит [{addr}] (Сигнал: {adv.rssi} dBm)"
                )
                return d
        print(f" -> Опит {i}/5: MX06 не е открит. Проверете дали е включен...")
    return None

async def print_imgs(imgs):
    dev = await find_mx06()
    if not dev:
        print("[ГРЕШКА] Принтерът MX06 не е открит по Bluetooth!\n")
        return

    for conn_attempt in range(1, 3):
        try:
            async with BleakClient(dev.address, timeout=20.0) as cl:
                await asyncio.sleep(0.4)
                try:
                    await cl.start_notify(CHAR_NOTIFY_UUID, lambda s, d: None)
                    await asyncio.sleep(0.1)
                except Exception:
                    pass

                print("[3/3] Свързан! Изпращане на данни към принтера...")
                for idx, im in enumerate(imgs, 1):
                    rows = prep_img(im)
                    print(f" -> Печат на страница {idx}/{len(imgs)} ({len(rows)} реда)...")
                    for c, p in [
                        (0xA3, [0x00]),
                        (0xAF, [0x00, DENSITY]),
                        (0xA4, [0x33]),
                        (0xBE, [0x01]),
                    ]:
                        await cl.write_gatt_char(
                            CHAR_WRITE_UUID, pkt(c, bytes(p)), response=False
                        )
                        await asyncio.sleep(0.06)

                    for r_i, r in enumerate(rows):
                        await cl.write_gatt_char(
                            CHAR_WRITE_UUID, pkt(0xA2, r), response=False
                        )
                        await asyncio.sleep(ROW_DELAY)
                        if r_i > 0 and r_i % 100 == 0:
                            print(f"    ...{r_i}/{len(rows)} реда")
                            await asyncio.sleep(0.2)

                    await cl.write_gatt_char(
                        CHAR_WRITE_UUID, pkt(0xA1, bytes([0x45, 0x00])), response=False
                    )
                    await asyncio.sleep(0.6)
                    await cl.write_gatt_char(
                        CHAR_WRITE_UUID, pkt(0xBD, bytes([0x00])), response=False
                    )
                    await asyncio.sleep(0.4)

                print("\n[ГОТОВО] Разпечатано успешно!\n")
                return
        except Exception as e:
            if conn_attempt == 1:
                print(f"[Повторен опит] Грешка при връзка ({e}), опитвам пак...")
                await asyncio.sleep(1.0)
            else:
                print(f"\n[ГРЕШКА ПРИ ПЕЧАТ] {e}\n")

def native_page_image(page):
    """Return the page's bitmap at native resolution if the page is just one
    unrotated image (that is how IrfanView prints a graphic). Rendering such a
    page instead would resample the bitmap and turn 1-2 px lines into dots."""
    infos = page.get_image_info(xrefs=True)
    if len(infos) != 1 or len(page.get_images()) != 1:
        return None
    if page.get_text().strip() or page.get_drawings():
        return None
    info = infos[0]
    w, h = info["width"], info["height"]
    x0, y0, x1, y1 = info["bbox"]
    bw, bh = x1 - x0, y1 - y0
    if w < 2 or h < 2 or bw <= 0 or bh <= 0:
        return None
    # rotated or skewed placement -> let the renderer handle it
    if abs((bw / bh) - (w / h)) / (w / h) > 0.02:
        return None
    doc = page.parent
    pix = pymupdf.Pixmap(doc, info["xref"])
    if pix.n != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def render_page(page):
    """Render one PDF page to an image for the 384-dot print head.

    A page that is a single bitmap (IrfanView print) is taken at native
    resolution. Otherwise the content is located with a fixed 2x probe render
    and, if narrower than the head, the page is re-rendered (clipped to the
    content area) at the exact zoom that maps it to PRINTER_WIDTH dots - so an
    A4 "Best fit" print of a tall graphic keeps full 1:1 detail.
    """
    native = native_page_image(page)
    if native is not None:
        return native

    probe_zoom = 2.0
    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(probe_zoom, probe_zoom),
        colorspace=pymupdf.csGRAY, alpha=False,
    )
    probe = Image.frombytes("L", [pix.width, pix.height], pix.samples)
    bbox = probe.point(lambda p: 255 if p < 245 else 0).getbbox()
    if not bbox:
        return probe

    # bbox in PDF points
    x0, y0, x1, y1 = (c / probe_zoom for c in bbox)
    bw, bh = x1 - x0, y1 - y0
    if bw <= 0 or bh <= 0:
        return probe

    zoom = min(MAX_RENDER_ZOOM, max(probe_zoom, PRINTER_WIDTH / bw))
    pad = 2.0  # keep antialiased edges of the content inside the clip
    clip = pymupdf.Rect(
        max(page.rect.x0, x0 - pad), max(page.rect.y0, y0 - pad),
        min(page.rect.x1, x1 + pad), min(page.rect.y1, y1 + pad),
    )
    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(zoom, zoom), clip=clip,
        colorspace=pymupdf.csGRAY, alpha=False,
    )
    return Image.frombytes("L", [pix.width, pix.height], pix.samples)


async def handle_job(gs):
    print("\n--- ЗАСЕЧЕН НОВ ДОКУМЕНТ ЗА ПЕЧАТ ---")
    print("[INFO] Изчакване Windows да приключи записа на файла...")
    
    # Изчакваме файлът да спре да расте И да бъде отключен от Spooler-а
    last_size = -1
    stable_count = 0
    while stable_count < 3:
        if not os.path.exists(PS_PORT_FILE):
            return
        curr_size = os.path.getsize(PS_PORT_FILE)
        if curr_size == last_size and curr_size > 0 and is_file_ready(PS_PORT_FILE):
            stable_count += 1
        else:
            stable_count = 0
        last_size = curr_size
        await asyncio.sleep(0.4)

    temp_ps = os.path.join(SPOOL_DIR, "job.ps")
    temp_pdf = os.path.join(SPOOL_DIR, "job.pdf")
    for f in (temp_ps, temp_pdf):
        if os.path.exists(f):
            os.remove(f)

    try:
        shutil.move(PS_PORT_FILE, temp_ps)
    except Exception as e:
        print(f"[ГРЕШКА] Файлът все още е заключен: {e}")
        return

    print(f"[INFO] Конвертиране на {last_size} байта в PDF чрез Ghostscript...")
    res = subprocess.run(
        [
            gs,
            "-dNOPAUSE",
            "-dBATCH",
            "-sDEVICE=pdfwrite",
            f"-sOutputFile={temp_pdf}",
            temp_ps,
        ],
        capture_output=True,
        text=True,
    )

    if not os.path.exists(temp_pdf) or os.path.getsize(temp_pdf) == 0:
        print("[ГРЕШКА] Ghostscript не успя да създаде PDF!")
        print("Детайли:", res.stderr)
        return

    doc = pymupdf.open(temp_pdf)
    imgs = []
    for p in doc:
        imgs.append(render_page(p))
    doc.close()

    if imgs and os.environ.get("FPB_CONTINUOUS", "") == "1" and len(imgs) > 1:
        n_pages = len(imgs)
        gap = 16
        width = max(i.width for i in imgs)
        height = sum(i.height for i in imgs) + gap * (n_pages - 1)
        strip = Image.new("RGB", (width, height), "white")
        y = 0
        for im in imgs:
            strip.paste(im, (0, y))
            y += im.height + gap
        imgs = [strip]
        print(f"[CONTINUOUS] {n_pages} страници слепени в strip {width}x{height} (безкраен печат)")

    if imgs:
        await print_imgs(imgs)
    else:
        print("[ГРЕШКА] Няма страници за печат в документа.")

    for f in (temp_ps, temp_pdf):
        if os.path.exists(f):
            os.remove(f)

async def main_loop():
    os.makedirs(SPOOL_DIR, exist_ok=True)
    print("====================================================")
    print(" FunPrint Mini (MX06) - Всичко в едно (Live Mode)")
    print("====================================================")

    gs = find_gs()
    if not gs:
        print("[КРИТИЧНА ГРЕШКА] Ghostscript НЕ Е ИНСТАЛИРАН!")
        return
    print(f"[OK] Ghostscript намерен: {gs}")
    print(f"[OK] Наблюдавам: {PS_PORT_FILE}")
    print("Пуснете печат от която и да е програма в Windows...\n")

    while True:
        # heartbeat: watcher.pyw проверява active.lock, за да не пуска дубликати
        try:
            with open(LOCK_FILE, "a"):
                os.utime(LOCK_FILE, None)
        except OSError:
            pass
        if os.path.exists(PS_PORT_FILE) and os.path.getsize(PS_PORT_FILE) > 0:
            await handle_job(gs)
        await asyncio.sleep(0.5)

def run_cli():
    """Direct image printing: python bridge.py --image file.png [--continuous]"""
    ap = argparse.ArgumentParser(description="FunPrintBridge - MX06 thermal bridge")
    ap.add_argument("--version", action="version", version=f"FunPrintBridge {__version__}")
    ap.add_argument("--image", help="print this image file directly (any height, no Windows spooling)")
    args = ap.parse_args()
    if not args.image:
        return False
    if not os.path.exists(args.image):
        print(f"[ГРЕШКА] Файлът не съществува: {args.image}")
        return True
    im = Image.open(args.image)
    print(f"[DIRECT] Печат на {args.image} ({im.width}x{im.height})...")
    asyncio.run(print_imgs([im]))
    return True


if __name__ == "__main__":
    if not run_cli():
        asyncio.run(main_loop())
