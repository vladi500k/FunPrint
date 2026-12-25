"""FunPrintBridge - standalone print test (no Windows spooling needed).

Generates a test pattern and prints it directly over BLE using the same
protocol as bridge.py. With --continuous it prints a very long strip
(384 x 3000 dots) to verify endless thermal paper feed.
"""
import asyncio
import argparse
import sys

from bleak import BleakClient, BleakScanner
from PIL import Image, ImageDraw

SERVICE_UUID = "0000ae30-0000-1000-8000-00805f9b34fb"
CHAR_WRITE_UUID = "0000ae01-0000-1000-8000-00805f9b34fb"
CHAR_NOTIFY_UUID = "0000ae02-0000-1000-8000-00805f9b34fb"
PRINTER_WIDTH = 384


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


def image_to_rows(img):
    img = img.convert("L").convert("1")
    w, h = img.size
    assert w == PRINTER_WIDTH
    rows, px = [], img.load()
    for y in range(h):
        rb = bytearray(PRINTER_WIDTH // 8)
        for x in range(PRINTER_WIDTH):
            if px[x, y] == 0:
                rb[x // 8] |= 1 << (x % 8)
        rows.append(bytes(rb))
    return rows


def make_pattern(moderate=False):
    height = 3000 if moderate else 240
    img = Image.new("L", (PRINTER_WIDTH, height), 255)
    d = ImageDraw.Draw(img)
    d.text((8, 6), "FunPrintBridge TEST", fill=0)
    d.text((8, 22), "MX06 / FunPrint Mini - 384 dots", fill=0)
    for y in range(44, height, 40):
        d.line((0, y, PRINTER_WIDTH - 1, y), fill=0, width=1)
        d.text((8, y + 4), f"row {y}", fill=0)
    return img


async def find_printer(address=None):
    if address:
        return address
    for _ in range(5):
        devs = await BleakScanner.discover(timeout=3.5, return_adv=True)
        for addr, (d, adv) in devs.items():
            name = (d.name or adv.local_name or "").upper()
            uuids = [u.lower() for u in (adv.service_uuids or [])]
            if "MX06" in name or SERVICE_UUID in uuids:
                return addr
    return None


async def print_image(img):
    address = await find_printer()
    if not address:
        print("ERROR: MX06 printer not found over BLE")
        return 1
    rows = image_to_rows(img)
    print(f"Connecting to {address}, sending {len(rows)} rows...")
    async with BleakClient(address, timeout=20.0) as cl:
        await asyncio.sleep(0.4)
        try:
            await cl.start_notify(CHAR_NOTIFY_UUID, lambda s, d: None)
            await asyncio.sleep(0.1)
        except Exception:
            pass
        for c, p in [(0xA3, [0]), (0xAF, [0, 0x45]), (0xA4, [0x33]), (0xBE, [1])]:
            await cl.write_gatt_char(CHAR_WRITE_UUID, pkt(c, bytes(p)), response=False)
            await asyncio.sleep(0.06)
        for i, r in enumerate(rows):
            await cl.write_gatt_char(CHAR_WRITE_UUID, pkt(0xA2, r), response=False)
            await asyncio.sleep(0.025)
            if i > 0 and i % 100 == 0:
                await asyncio.sleep(0.2)
        await cl.write_gatt_char(CHAR_WRITE_UUID, pkt(0xA1, bytes([0x45, 0])), response=False)
        await asyncio.sleep(0.6)
        await cl.write_gatt_char(CHAR_WRITE_UUID, pkt(0xBD, bytes([0])), response=False)
        await asyncio.sleep(0.4)
    print("PRINT DONE")
    return 0


def main():
    ap = argparse.ArgumentParser(description="FunPrintBridge print test")
    ap.add_argument("--continuous", action="store_true",
                    help="print a 3000-row strip (tests endless paper feed)")
    ap.add_argument("--connect-only", action="store_true",
                    help="only verify BLE connectivity, do not print")
    args = ap.parse_args()

    if args.connect_only:
        async def probe():
            addr = await find_printer()
            print("ADDRESS:", addr or "NOT FOUND")
            if not addr:
                return 1
            async with BleakClient(addr, timeout=15.0) as cl:
                print("CONNECTED:", cl.is_connected)
                print("SERVICES:", len(cl.services))
            return 0
        return asyncio.run(probe())

    img = make_pattern(moderate=args.continuous)
    return asyncio.run(print_image(img))


if __name__ == "__main__":
    sys.exit(main())
