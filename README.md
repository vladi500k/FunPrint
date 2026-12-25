# FunPrintBridge - MX06 / FunPrint Mini за Windows

**Печатай от всяка Windows програма на Bluetooth термопринтер FunPrint MX06 (FunPrint Mini, 58mm, 384 dots).**

`FunPrintBridge` е локален мост: Windows печата към PostScript "принтер" (порт = файл),
а `bridge.py` превръща файла в изображения и ги изпраща по BLE (Bluetooth LE) към MX06.
Резултат: **Print от Word, Notepad, браузър, IrfanView... -> термо хартия** - без мобилно приложение.

## Характеристики / Features
- 🖨️ Печат от **всяка** Windows програма (Microsoft PS Class Driver -> файл)
- 📶 **Bluetooth LE** връзка директно към MX06 (Service `0000ae30-...`)
- 📏 Ширина 384 dots (48mm печат върху 58mm хартия)
- ♾️ **Непрекъснат (безкрайно дълъг) печат** - произволна височина на изображението
- 🔄 Автоматично завъртане за landscape изображения
- 🧹 Автоматично изрязване на празните полета (crop)
- 🖼️ **IrfanView / снимки**: страница с едно изображение се печата в оригинална
  резолюция (1:1 dots, без ресемплиране) - "Best fit" на A4 не размива дълга графика
- 🧪 Тестове за сканиране, свързване и печат (`tests/`)
- 🪟 Готов инсталатор за нова Windows машина (`install.ps1`)

## Спецификации / Specifications
| Параметър | Стойност |
|---|---|
| Принтер | FunPrint MX06 ("FunPrint Mini") |
| Тип | Портативен BLE термопринтер, 58 mm |
| Ширина на печат | 48 mm / 384 dots / 203 dpi |
| Интерфейс | BLE GATT: service `0000ae30-0000-1000-8000-00805f9b34fb` |
| Windows порт | `C:\FunPrintBridge\spool\print_output.ps` (файл) |
| Драйвер | Microsoft PS Class Driver |
| Верига | Windows -> PS файл -> Ghostscript (PDF) -> PyMuPDF (PNG) -> Pillow (1-bit) -> BLE |

Пълни спецификации: [`docs/SPECIFICATIONS.md`](docs/SPECIFICATIONS.md)
Протокол: [`docs/PROTOCOL.md`](docs/PROTOCOL.md) · Настройка: [`docs/SETUP_WINDOWS.md`](docs/SETUP_WINDOWS.md) · Проблеми: [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md)

## Бърз старт (Quick start)
```powershell
# 1. Инсталация
git clone https://github.com/<USER>/FunPrintBridge.git C:\FunPrintBridge
cd C:\FunPrintBridge
python -m pip install -r requirements.txt

# 2. Регистриране на принтера (Administrator PowerShell)
powershell -ExecutionPolicy Bypass -File .\install.ps1

# 3. Стартиране на моста
Start_FunPrint.bat

# 4. Печат от Windows
"Hello MX06" | Out-Printer -Name "FunPrint MX06"
```

## Непрекъснат печат (Endless / continuous printing)
- Всяко изображение се мащабира до **384 px ширина**; височината е неограничена.
  Редовете се стриймват като `A2` BLE пакети - хартията се подава непрекъснато.
- Многостраничен документ + `FPB_CONTINUOUS=1` -> страниците се слепват в един
  дълъг strip и се печатат без прекъсване.
- Директно печатане на дълго изображение (без Windows печат):
  ```powershell
  python bridge.py --image screenshot.png
  python tests\test_print.py --continuous   # 384x3000 тестов strip
  ```

## Тестове / Tests
Реални резултати (2026-12-25): виж [`docs/TEST_REPORT.md`](docs/TEST_REPORT.md)
- BLE откриване на MX06 (RSSI -49 dBm) + GATT връзка - OK
- Кратък печат: 240 реда - OK
- Непрекъснат печат: **3000 реда ≈ 37.5 cm** термо хартия без прекъсване - OK
- Печат от IrfanView (A4 Best fit) на графика 384x8000 -> **8000 реда, 1:1** (T8)
- E2E печат от IrfanView (A4 Best fit, 384x1000 -> 1000 реда) до термо хартия - OK (T9)

Проби без хартия (IrfanView настройки -> брой редове за печат):
```powershell
python scripts\irfanview_probe.py
python scripts\probe_preview.py iv_tests\x8k_opt1.pdf iv_tests\preview_x8k_opt1.png
```

## Снимки / Photos
![Spec card](photos/spec-card.png)
![Test pattern](photos/test-pattern.png)

> Реални снимки: добавете в `photos/` (виж [`photos/README.md`](photos/README.md)).
> Препоръчителни имена: `printer-front.jpg`, `printer-led.jpg`, `print-sample.jpg`,
> `windows-printer-list.png`, `bridge-running.png`.

## Референци / References
- Протокол "cat printer" (0x51 0x78 кадри) - виж [`docs/PROTOCOL.md`](docs/PROTOCOL.md)
- bleak - BLE за Python: https://github.com/hbldh/bleak
- Ghostscript: https://ghostscript.com/releases/gsdnld.html
- PyMuPDF: https://pymupdf.readthedocs.io/
- Pillow: https://pillow.readthedocs.io/

## Структура
```
FunPrintBridge/
├── bridge.py            # основен мост (Windows PS -> PDF -> BLE)
├── watcher.pyw          # watch spool файла
├── Start_FunPrint.bat   # стартер
├── fix.ps1              # диагностика/ремонт на опашката
├── install.ps1          # инсталация на принтера
├── printer_profile.json # профил на принтера (за reuse)
├── docs/                # спецификации, протокол, setup, troubleshooting
├── photos/              # снимки (за GitHub дискавъри)
└── tests/               # scan/connect/print тестове
```

## Лиценз
MIT - виж [LICENSE](LICENSE).

## English summary
Windows printing bridge for the FunPrint MX06 ("FunPrint Mini") BLE thermal printer:
Windows print jobs go to a PostScript file port, `bridge.py` converts PS -> PDF (Ghostscript)
-> raster images (PyMuPDF) -> 1-bit bitmap rows (Pillow, 384 dots) and streams them over BLE.
Supports continuous printing of arbitrarily long strips and multi-page stitching.
