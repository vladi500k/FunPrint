"""IrfanView print-settings probe (no paper wasted): renders INI variants,
prints graphic via i_view64 /print, converts spool PS->PDF and estimates
rows that bridge.py would send (pages + rows per page).
"""
import glob
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bridge  # prep_img / constants

IV = r"C:\Program Files\IrfanView\i_view64.exe"
SPOOL_DIR = os.path.join(ROOT, "spool")
SPOOL_FILE = os.path.join(SPOOL_DIR, "print_output.ps")
WORK = os.path.join(ROOT, "iv_tests")
BASE_INI = os.path.join(os.environ["APPDATA"], "IrfanView", "i_view64.ini")
IMG = os.environ.get("FPB_PROBE_IMG", os.path.join(ROOT, "tests", "graphic_long.png"))
GS = glob.glob(r"C:\Program Files\gs\gs*\bin\gswin64c.exe")[0]


def write_variant_ini(overrides):
    """Patch the REAL IrfanView ini (temporary; caller restores backup)."""
    with open(BASE_INI, encoding="utf-16") as f:
        lines = f.read().splitlines()
    out, in_print = [], False
    for ln in lines:
        s = ln.strip()
        if s.startswith("["):
            in_print = s.lower() == "[print]"
            out.append(ln)
            continue
        if in_print and "=" in ln:
            k = ln.split("=", 1)[0].strip()
            if k in overrides:
                ln = f"{k}={overrides[k]}"
        out.append(ln)
    with open(BASE_INI, "w", encoding="utf-16") as f:
        f.write("\r\n".join(out) + "\r\n")


def run_probe(name, overrides):
    write_variant_ini(overrides)
    if os.path.exists(SPOOL_FILE):
        os.remove(SPOOL_FILE)
    try:
        subprocess.run(
            [IV, IMG, "/print=FunPrint MX06"],
            timeout=60, capture_output=True,
        )
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/IM", "i_view64.exe"], capture_output=True)
        return f"{name}: TIMEOUT"
    for _ in range(60):
        if os.path.exists(SPOOL_FILE) and os.path.getsize(SPOOL_FILE) > 0:
            break
        time.sleep(0.25)
    if not os.path.exists(SPOOL_FILE):
        return f"{name}: NO SPOOL FILE"
    prev = -1
    for _ in range(40):
        cur = os.path.getsize(SPOOL_FILE)
        if cur == prev and cur > 0:
            break
        prev = cur
        time.sleep(0.3)
    ps = os.path.join(WORK, name + ".ps")
    pdf = os.path.join(WORK, name + ".pdf")
    if os.path.exists(ps):
        os.remove(ps)
    shutil.move(SPOOL_FILE, ps)
    subprocess.run(
        [GS, "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", "-dQUIET",
         f"-sOutputFile={pdf}", ps],
        capture_output=True,
    )
    if not os.path.exists(pdf):
        return f"{name}: GS FAILED"
    import pymupdf
    from PIL import Image
    doc = pymupdf.open(pdf)
    rows_per_page = []
    for page in doc:
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        rows_per_page.append(len(bridge.prep_img(img)))
    doc.close()
    total = sum(rows_per_page)
    return (f"{name} [{overrides}]: pages={len(rows_per_page)} "
            f"rows/page={rows_per_page} total={total}")


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    backup = BASE_INI + ".bak"
    shutil.copyfile(BASE_INI, backup)
    probes = []
    for sp in sys.argv[1:]:
        name, _, rest = sp.partition(":")
        ov = {}
        for kv in rest.split(","):
            if "=" in kv:
                k, v = kv.split("=", 1)
                ov[k] = v
        probes.append((name, ov))
    if not probes:
        probes = [
            ("opt0_original", {"Option": "0"}),
            ("opt1_bestfit", {"Option": "1"}),
            ("opt2_stretch", {"Option": "2"}),
            ("opt3_custom", {"Option": "3"}),
        ]
    try:
        for name, ov in probes:
            print(run_probe(name, ov), flush=True)
    finally:
        shutil.copyfile(backup, BASE_INI)
        print("INI restored from backup", flush=True)
