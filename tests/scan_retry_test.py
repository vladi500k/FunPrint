"""FunPrintBridge - scan with retries (same logic as bridge.py find_mx06)."""
import asyncio
import sys

from bleak import BleakScanner

SERVICE_UUID = "0000ae30-0000-1000-8000-00805f9b34fb"


async def find_mx06(attempts=5, timeout=3.5):
    for i in range(1, attempts + 1):
        devs = await BleakScanner.discover(timeout=timeout, return_adv=True)
        for addr, (d, adv) in devs.items():
            name = (d.name or adv.local_name or "").upper()
            uuids = [u.lower() for u in (adv.service_uuids or [])]
            if "MX06" in name or SERVICE_UUID in uuids:
                print(f"FOUND attempt {i}: {addr} name='{name}' RSSI={adv.rssi}")
                return d
        print(f"attempt {i}/{attempts}: not found ({len(devs)} devices seen)")
    return None


async def main():
    d = await find_mx06()
    if d:
        print("RESULT: MX06 DETECTED ->", d.address)
        return 0
    print("RESULT: MX06 NOT DETECTED after 5 attempts")
    return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
