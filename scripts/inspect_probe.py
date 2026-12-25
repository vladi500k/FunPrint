"""Inspect a probe PDF: replicate bridge rows and count horizontal line groups."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bridge
import pymupdf
from PIL import Image


def analyze(pdf):
    doc = pymupdf.open(pdf)
    total_rows = 0
    line_groups = 0
    last_dark = None
    for page in doc:
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        rows = bridge.prep_img(img)
        total_rows += len(rows)
        prev = False
        first = None
        for i, r in enumerate(rows):
            bits = sum(bin(b).count("1") for b in r)
            dark = bits > 250
            if dark and not prev:
                line_groups += 1
                if first is None:
                    first = i
                last_dark = i
            prev = dark
        print(f"  page: rows={len(rows)} first_line_row={first}")
    doc.close()
    print(f"{pdf}: total_rows={total_rows} line_groups={line_groups} last_line_row={last_dark}")


for f in sys.argv[1:]:
    analyze(f)
