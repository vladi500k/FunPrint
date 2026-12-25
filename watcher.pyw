import os
import subprocess
import time

PS_FILE = r"C:\FunPrintBridge\spool\print_output.ps"
BAT_FILE = r"C:\FunPrintBridge\Start_FunPrint.bat"
LOCK_FILE = r"C:\FunPrintBridge\spool\active.lock"
WORK_DIR = r"C:\FunPrintBridge"

print("Наблюдението на папката е стартирано. Чакам файл за печат...")

while True:
    if os.path.exists(PS_FILE):
        size = os.path.getsize(PS_FILE)
        if size > 0:
            lock_exists = os.path.exists(LOCK_FILE)
            lock_expired = (
                (time.time() - os.path.getmtime(LOCK_FILE) > 25)
                if lock_exists
                else True
            )

            if not lock_exists or lock_expired:
                print(
                    f"[ОТКРИТ ФАЙЛ] Размер: {size} байта. Стартирам {BAT_FILE}..."
                )
                subprocess.Popen(
                    ["cmd.exe", "/c", "start", "", BAT_FILE],
                    cwd=WORK_DIR,
                    shell=False,
                )
                time.sleep(5)
            else:
                print(
                    "[ЧАКАНЕ] Има активен active.lock файл (предният печат още тече или е забило)."
                )
                time.sleep(2)
    time.sleep(0.5)
