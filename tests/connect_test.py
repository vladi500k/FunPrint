"""FunPrintBridge - direct BLE connection test.
Connects to the paired MX06 printer by its BLE address and inspects
GATT services/characteristics used by the print protocol.
"""
import asyncio
import sys

from bleak import BleakClient

PRINTER_ADDRESS = "F1:12:09:BD:CB:D9"
SERVICE_UUID = "0000ae30-0000-1000-8000-00805f9b34fb"
CHAR_WRITE_UUID = "0000ae01-0000-1000-8000-00805f9b34fb"
CHAR_NOTIFY_UUID = "0000ae02-0000-1000-8000-00805f9b34fb"


async def main():
    print(f"Connecting to {PRINTER_ADDRESS} ...")
    async with BleakClient(PRINTER_ADDRESS, timeout=20.0) as cl:
        print(f"Connected: {cl.is_connected}")
        print("\nServices:")
        for svc in cl.services:
            print(f"  [SVC] {svc.uuid}  {svc.description}")
            for ch in svc.characteristics:
                print(f"     [CHR] {ch.uuid}  props={ch.properties}")

        has_write = cl.services.get_characteristic(CHAR_WRITE_UUID) is not None
        has_notify = cl.services.get_characteristic(CHAR_NOTIFY_UUID) is not None
        print(f"\nwrite char (ae01): {has_write}")
        print(f"notify char (ae02): {has_notify}")
        if has_notify:
            try:
                await cl.start_notify(CHAR_NOTIFY_UUID, lambda s, d: None)
                print("notify subscribed: OK")
            except Exception as e:
                print(f"notify subscribe failed: {e}")
        print("\nRESULT:", "READY FOR PRINT" if (has_write and has_notify) else "INCOMPLETE")
        return 0 if (has_write and has_notify) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
