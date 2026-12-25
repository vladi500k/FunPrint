"""FunPrintBridge - extended wake-up test: scan + direct connect retries."""
import asyncio
import sys

from bleak import BleakClient, BleakScanner

PRINTER_ADDRESS = "F1:12:09:BD:CB:D9"
SERVICE_UUID = "0000ae30-0000-1000-8000-00805f9b34fb"


async def try_scan():
    devs = await BleakScanner.discover(timeout=4.0, return_adv=True)
    for addr, (d, adv) in devs.items():
        name = (d.name or adv.local_name or "").upper()
        uuids = [u.lower() for u in (adv.service_uuids or [])]
        if "MX06" in name or SERVICE_UUID in uuids:
            return d
    return None


async def try_connect(addr):
    try:
        async with BleakClient(addr, timeout=8.0) as cl:
            if cl.is_connected:
                svcs = [str(s.uuid) for s in cl.services]
                return True, svcs
    except Exception as e:
        return False, str(e)
    return False, "not connected"


async def main():
    for i in range(1, 7):
        print(f"--- Wake attempt {i}/6 ---")
        d = await try_scan()
        if d:
            print(f"SCAN HIT: {d.address} name={d.name}")
            ok, info = await try_connect(d.address)
            print("CONNECT:", "OK" if ok else "FAIL", info)
            if ok:
                return 0
        else:
            print("scan: no MX06 advertisement")
            ok, info = await try_connect(PRINTER_ADDRESS)
            print("direct connect:", "OK" if ok else "FAIL", str(info)[:120])
            if ok:
                return 0
        await asyncio.sleep(2)
    print("RESULT: printer still unreachable after 6 wake attempts")
    return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
