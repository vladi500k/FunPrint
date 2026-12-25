"""FunPrintBridge - PDF -> print-rows regression test (no printer, no IrfanView).

Builds PDFs that mimic what the print pipeline produces and checks that
bridge.render_page()/prep_img() keep the full detail:

 1. IrfanView-like page: one bitmap drawn small on A4 (e.g. "Best fit" of a tall
    graphic) -> bitmap is taken at native resolution (rows == image height).
 2. Vector text page (Word / Notepad) -> rendered, non-empty rows.
 3. Rotated bitmap placement -> falls back to the renderer (not native rows).
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bridge  # noqa: E402
import pymupdf  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

W, H = bridge.PRINTER_WIDTH, 600
failures = []


def make_graphic(path):
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W - 1, 29), fill="black")
    for y in range(60, H - 30, 100):
        d.line((0, y, W - 1, y), fill="black", width=2)  # 2 px lines
    d.rectangle((0, H - 30, W - 1, H - 1), fill="black")
    img.save(path)
    return img


def check(name, cond, detail):
    print(("  OK   " if cond else "  FAIL ") + f"{name}: {detail}")
    if not cond:
        failures.append(name)


def render(path, index=0):
    """Render page `index` of a PDF and close the document (Windows locks)."""
    doc = pymupdf.open(path)
    try:
        page = doc[index]
        native = bridge.native_page_image(page)
        rows = bridge.prep_img(bridge.render_page(page))
        return native, rows
    finally:
        doc.close()


with tempfile.TemporaryDirectory() as tmp:
    graphic = os.path.join(tmp, "graphic.png")
    make_graphic(graphic)

    # 1. IrfanView-like: 384x600 bitmap shrunk to a narrow A4 rect
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_image(pymupdf.Rect(36, 36, 90, 120), filename=graphic)
    pdf = os.path.join(tmp, "irfanview_like.pdf")
    doc.save(pdf)
    doc.close()

    native, rows = render(pdf)
    check("native bitmap (IrfanView Best fit)", len(rows) == H, f"rows={len(rows)} expected={H}")
    check("native bitmap keeps 384 width", native is not None and native.width == W,
          f"image={native.size if native else None}")

    # 1b. 8K-like graphic: native rows must be preserved exactly
    tall = os.path.join(tmp, "graphic_8k.png")
    Image.new("RGB", (W, 8000), "white").save(tall)
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_image(pymupdf.Rect(36, 36, 73, 806), filename=tall)
    pdf8k = os.path.join(tmp, "irfanview_8k.pdf")
    doc.save(pdf8k)
    doc.close()
    _, rows8k = render(pdf8k)
    check("native 8K bitmap", len(rows8k) == 8000, f"rows={len(rows8k)} expected=8000")

    # 2. Vector text page (wide content -> renderer)
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "FunPrintBridge render test - vector text", fontsize=14)
    pdf_vec = os.path.join(tmp, "vector.pdf")
    doc.save(pdf_vec)
    doc.close()
    native_vec, rows_vec = render(pdf_vec)
    check("vector page rendered", 0 < len(rows_vec) < 200 and native_vec is None,
          f"rows={len(rows_vec)} native={native_vec is not None}")

    # 3. Rotated placement -> renderer fallback (aspect mismatch)
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_image(pymupdf.Rect(100, 100, 300, 400), filename=graphic, rotate=90)
    pdf_rot = os.path.join(tmp, "rotated.pdf")
    doc.save(pdf_rot)
    doc.close()
    native_rot, rows_rot = render(pdf_rot)
    check("rotated placement not native", native_rot is None, "renderer fallback")
    check("rotated page rendered", len(rows_rot) > 0, f"rows={len(rows_rot)}")

print()
if failures:
    print("FAILED:", ", ".join(failures))
    sys.exit(1)
print("ALL RENDER TESTS PASSED")
