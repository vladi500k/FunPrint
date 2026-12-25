"""FunPrintBridge - Bluetooth scan test.
Detects FunPrint MX06 / MX06 Mini thermal printer over BLE.
"""
import asyncio
import sys

try:
    from bleak import BleakScanner
except ImportError:
    print("[ERROR] bleak is not installed. Run: pip install bleak")
    sys.exit(1)

SERVICE_UUID = "0000ae30-0000-1000-8000-00805f9b34fb"
ADV_UUID = "0000af30-0000-1000-8000-00805f9b34fb"


async def main():
    print("Scanning for BLE devices (10s)...")
    devs = await BleakScanner.discover(timeout=10.0, return_adv=True)
    found = False
    print(f"Devices found: {len(devs)}\n")
    for addr, (d, adv) in sorted(devs.items()):
        name = d.name or adv.local_name or "(no name)"
        uuids = [u.lower() for u in (adv.service_uuids or [])]
        hit = SERVICE_UUID in uuids or ADV_UUID in uuids or "MX06" in name.upper()
        mark = " <== PRINTER" if hit else ""
        print(f"  {addr}  {name}  RSSI={adv.rssi} dBm  uuids={uuids}{mark}")
        if hit:
            found = True
    print("\nRESULT:", "MX06 PRINTER DETECTED" if found else "printer NOT found")
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
