<div align="center">

<img src="photos/og-image.png" alt="FunPrintBridge - print from any Windows app to FunPrint MX06 / FunPrint Mini 58 mm BLE thermal printer" width="100%">

# FunPrintBridge

**Print from any Windows app to a FunPrint MX06 / FunPrint Mini 58 mm Bluetooth LE thermal printer.**

[English](#english) · [Български](#български) · [Live page](https://vladi500k.github.io/FunPrint/) · [Setup](docs/SETUP_WINDOWS.md) · [Protocol](docs/PROTOCOL.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Test report](docs/TEST_REPORT.md)

[![Live page](https://img.shields.io/badge/page-vladi500k.github.io%2FFunPrint-58a6ff)](https://vladi500k.github.io/FunPrint/)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![BLE](https://img.shields.io/badge/BLE-GATT%2051%2078%20frames-orange)

</div>

---

<a id="english"></a>

## English

**FunPrintBridge** turns a pocket **FunPrint MX06** (also sold as **FunPrint Mini**, a "cat printer" class 58 mm BLE thermal printer) into a normal Windows printer. Every Windows program can print to it - Word, Notepad, IrfanView, a browser, PowerShell - with **no phone app, no vendor driver and no page limit** (endless thermal paper).

### How it works

![FunPrintBridge architecture - Windows app, PS Class Driver, bridge.py, Ghostscript, PyMuPDF, Pillow, BLE GATT, MX06](photos/architecture.png)

1. Windows prints to the virtual printer **FunPrint MX06** (Microsoft PS Class Driver) whose port is a file: `C:\FunPrintBridge\spool\print_output.ps`.
2. `bridge.py` watches that file, waits until the write is finished and converts PostScript -> PDF with **Ghostscript**.
3. **PyMuPDF** renders each page (a single-bitmap page, e.g. from IrfanView, is read at its native resolution - 1:1).
4. **Pillow** crops, boosts contrast and packs the image into 384-dot 1-bit rows.
5. Rows are streamed to the printer over **Bluetooth LE** (`0x51 0x78` cat-printer frames, CRC8), so the paper feeds continuously for any height.

### Features

| | Feature |
|---|---|
| 🖨️ | Print from **any** Windows app (print-to-file PostScript driver) |
| 📶 | Bluetooth LE GATT: service `0000ae30-...`, write `0000ae01-...`, notify `0000ae02-...` |
| 📏 | 384 dots / 48 mm printable, 203 dpi, 1-bit bitmap (48 bytes per row) |
| ♾️ | **Endless paper** - arbitrary image height, rows streamed with `A2` packets (8000 rows ~ 1 m tested) |
| 🖼️ | **1:1 native bitmaps** - IrfanView "Best fit on A4" of a 384x8000 graphic still prints 8000 rows |
| 🔄 | Auto-rotate for real landscape photos, auto-crop of white margins |
| 🧪 | Tests for scan / connect / print / render - `tests/test_render.py` needs no printer |
| 🪟 | One-click installer (`install.ps1`), spooler repair (`fix.ps1`), CLI (`bridge.py --image`) |
| 📄 | Bilingual docs: setup, protocol, specifications, troubleshooting, test report |

### Install (Windows 10/11)

Requirements: Python 3.10+, [Ghostscript 10.x](https://ghostscript.com/releases/gsdnld.html), the MX06 paired in *Settings -> Bluetooth & devices*, printer switched on (press its button to wake it).

```powershell
git clone https://github.com/vladi500k/FunPrint.git C:\FunPrintBridge
cd C:\FunPrintBridge
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\install.ps1   # run as Administrator
Start_FunPrint.bat
```

Then print from anywhere:

```powershell
"Hello MX06" | Out-Printer -Name "FunPrint MX06"
```

...or **Ctrl+P -> FunPrint MX06** in Word, IrfanView, your browser, etc.

Full step-by-step guide: [`docs/SETUP_WINDOWS.md`](docs/SETUP_WINDOWS.md).

### Usage

```powershell
# Print any image directly (no Windows spooling)
python bridge.py --image screenshot.png

# Long / endless strip test (384 x 3000 dots, ~37.5 cm of paper)
python tests\test_print.py --continuous
```

- Multi-page documents: every page is sent one after another; with `FPB_CONTINUOUS=1` the pages are stitched into one long strip and printed without page breaks.
- IrfanView / photos: keep IrfanView at *Option = Best fit to page* (the default) - the bridge reads the embedded bitmap at native resolution, so nothing is blurred.
- Windows spooler problems: `powershell -ExecutionPolicy Bypass -File .\fix.ps1`.

### Tests

Real results: [`docs/TEST_REPORT.md`](docs/TEST_REPORT.md)

| Test | Result |
|---|---|
| BLE scan + GATT connect (MX06, RSSI -49 dBm) | OK |
| Short print (240 rows) | OK |
| Continuous print (3000 rows, ~37.5 cm) | OK |
| Windows 11 E2E: `Out-Printer` -> spool -> bridge -> BLE -> paper | OK |
| IrfanView E2E: 384x1000 graphic at "Best fit on A4" -> 1000 rows 1:1 | OK |
| 384x8000 graphic -> 8000 rows (offline render test) | OK |

### FAQ

**Does it work with the FunPrint MX06 / FunPrint Mini?** Yes - that is the tested device (58 mm, 384 dots, service `0000ae30-...`).
**Do I need the FunPrint phone app?** No. The bridge talks to the printer directly over Bluetooth LE.
**Can I print photos or very long screenshots?** Yes. The paper feed is continuous - height is not limited by pages.
**Does it print colours?** No - direct thermal is 1-bit black/white; greys are converted with contrast + dithering.
**Which Windows versions?** Windows 10 and 11 (x64), PowerShell 5.1+.
**Is it free?** MIT license - free for personal and commercial use.
**Another 58 mm "cat printer" clone?** If it exposes service `0000ae30-...` and the same `0x51 0x78` protocol it will probably work; test with `python tests\test_print.py --connect-only`.

### Photos

![Spec card: FunPrint MX06 / FunPrint Mini protocol and pipeline](photos/spec-card.png)
![Real print output of a 384x2000 graphic on 58 mm thermal paper](photos/print-sample.png)
![FunPrintBridge console log during an IrfanView print](photos/bridge-console.png)

The promo banner below is printed on the MX06 itself (384 dots, 485 rows) - QR code points to the live page:

![Promo banner printed on the MX06: FunPrintBridge, print from any Windows app, QR code and URL](photos/promo-banner.png)

Real photos of the printer (`printer-front.jpg`, `printer-led.jpg`, `print-sample.jpg`, `windows-printer-list.png`) are welcome - see [`photos/README.md`](photos/README.md).

### Where to buy

All marketplace listings and searches live in the **Shop tab** of the site:
[**vladi500k.github.io/FunPrint/shop/**](https://vladi500k.github.io/FunPrint/shop/) (BG: [/bg/shop/](https://vladi500k.github.io/FunPrint/bg/shop/)) -
together with what to check before buying and the affiliate disclosure.

The bridge is built and tested on the **FunPrint MX06** (also sold as **FunPrint Mini**): 58 mm paper,
384 dots, BLE service `0000ae30-...`. One listing that ships the printer together with 5 paper rolls:

- **Flipkart (IN):** [Milestone MX06 58mm Receipt + Label Thermal Bluetooth Printer + 5pcs Roll](https://www.flipkart.com/milestone-mx06-58mm-receipt-label-thermal-bluetooth-printer-5pcs-roll/p/itm494d199c815c8) - seller *MilestonePrinters*, 203 dpi, 1000 mAh battery, auto cutter.

<p>
  <img src="photos/marketplace/mx06-shop-4.jpg" alt="FunPrint MX06 in the box: printer, 5 thermal paper rolls and a USB cable" width="360">
  <img src="photos/marketplace/mx06-shop-1.jpg" alt="FunPrint MX06 paired with a phone over Bluetooth" width="360">
</p>

> The link is a third-party marketplace offer - price, stock and shipping vary, and the photos belong
> to the seller (see [`photos/marketplace/README.md`](photos/marketplace/README.md)).
> Any other 58 mm "cat printer" clone that exposes BLE service `0000ae30-...` and the `0x51 0x78`
> protocol should work too - check with `python tests\test_print.py --connect-only`.

> **Maintainer note (affiliate):** the Shop pages are generated by `scripts/make_shop.py`. Fill the
> `AFFILIATE` dict there (`amazon_tag`, `flipkart_affid`, `ebay_campid`, `aliexpress_link`) and re-run
> `python scripts\make_shop.py` - the links then carry the tracking parameter and
> `rel="sponsored noopener nofollow"`. The page always shows the affiliate disclosure.

### Support the project

FunPrintBridge is free (MIT) and stays free - nothing is locked, no feature sits behind a paywall.
If it saved you a phone app, a vendor driver or a small nervous breakdown, you can send a bonus:

| | |
|---|---|
| **Revolut** | [revolut.me/kpacu500](https://revolut.me/kpacu500) - opens Revolut with the recipient already filled in |
| **Binance Pay** | [app.binance.com/uni-qr/8aJjj37u](https://app.binance.com/uni-qr/8aJjj37u) (User-a0cd44ae) - or scan the QR below |

<img src="photos/binance-qr.png" alt="Binance Pay QR code for FunPrintBridge (User-a0cd44ae)" width="232" height="328">

Sponsoring unlocks nothing - everything is already unlocked. It only makes the author smile and the
printer print one more receipt. The printer cannot count money, but it can print a receipt for your
generosity.

### License

MIT - see [LICENSE](LICENSE).

---

<a id="български"></a>

## Български

[↑ English](#english)

**FunPrintBridge** прави джобния **FunPrint MX06** (продаван и като **FunPrint Mini** - 58 mm Bluetooth LE термопринтер от класа на "cat printer") обикновен Windows принтер. Печатайте към него от **всяка програма** - Word, Notepad, IrfanView, браузър, PowerShell - **без мобилно приложение, без фирмен драйвер и без ограничение на дължината** (безкрайна термо хартия).

### Как работи

![Архитектура на FunPrintBridge - Windows програма, PS Class Driver, bridge.py, Ghostscript, PyMuPDF, Pillow, BLE GATT, MX06](photos/architecture.png)

1. Windows печата към виртуалния принтер **FunPrint MX06** (Microsoft PS Class Driver), чийто порт е файл: `C:\FunPrintBridge\spool\print_output.ps`.
2. `bridge.py` наблюдава файла, изчаква записът да приключи и конвертира PostScript -> PDF с **Ghostscript**.
3. **PyMuPDF** растеризира страниците (страница с едно изображение, напр. от IrfanView, се взема в оригиналната ѝ резолюция - 1:1).
4. **Pillow** изрязва полетата, усилва контраста и пакетира изображението в редове по 384 точки (1-bit).
5. Редовете се изпращат по **Bluetooth LE** (кадри `0x51 0x78` + CRC8), затова хартията се подава непрекъснато на произволна дължина.

### Характеристики

| | Характеристика |
|---|---|
| 🖨️ | Печат от **всяка** Windows програма (PostScript драйвер с порт-файл) |
| 📶 | Bluetooth LE GATT: service `0000ae30-...`, write `0000ae01-...`, notify `0000ae02-...` |
| 📏 | 384 точки / 48 mm печат, 203 dpi, 1-bit bitmap (48 байта на ред) |
| ♾️ | **Безкрайна хартия** - произволна височина, редовете се стриймват с `A2` пакети (тествано 8000 реда ~ 1 m) |
| 🖼️ | **1:1 без ресемплиране** - графика 384x8000, отпечатана от IrfanView на A4 "Best fit", дава 8000 реда |
| 🔄 | Автоматично завъртане на landscape снимки и автоматично изрязване на белите полета |
| 🧪 | Тестове за сканиране / свързване / печат / рендер - `tests\test_render.py` не иска принтер |
| 🪟 | Инсталатор с една команда (`install.ps1`), ремонт на опашката (`fix.ps1`), CLI (`bridge.py --image`) |
| 📄 | Документация на два езика: настройка, протокол, спецификации, проблеми, тестове |

### Инсталация (Windows 10/11)

Изисквания: Python 3.10+, [Ghostscript 10.x](https://ghostscript.com/releases/gsdnld.html), MX06 сдвоен в *Settings -> Bluetooth & devices*, принтерът включен (натисни бутона му, за да излезе от sleep).

```powershell
git clone https://github.com/vladi500k/FunPrint.git C:\FunPrintBridge
cd C:\FunPrintBridge
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\install.ps1   # като Administrator
Start_FunPrint.bat
```

Печат от всяка програма:

```powershell
"Hello MX06" | Out-Printer -Name "FunPrint MX06"
```

...или **Ctrl+P -> FunPrint MX06** в Word, IrfanView, браузъра и т.н.

Подробно ръководство стъпка по стъпка: [`docs/SETUP_WINDOWS.md`](docs/SETUP_WINDOWS.md).

### Употреба

```powershell
# Директен печат на изображение (без Windows spooler)
python bridge.py --image screenshot.png

# Дълъг / безкраен тестов strip (384 x 3000 точки, ~37.5 cm хартия)
python tests\test_print.py --continuous
```

- Многостранични документи: страниците се изпращат една след друга; с `FPB_CONTINUOUS=1` се слепват в един дълъг strip и се печатат без прекъсване.
- IrfanView / снимки: оставете *Option = Best fit to page* (по подразбиране) - bridge-ът взима вграденото изображение в оригинална резолюция, нищо не се размива.
- Проблеми с Windows опашката: `powershell -ExecutionPolicy Bypass -File .\fix.ps1`.

### Тестове

Реални резултати: [`docs/TEST_REPORT.md`](docs/TEST_REPORT.md)

| Тест | Резултат |
|---|---|
| BLE сканиране + GATT връзка (MX06, RSSI -49 dBm) | OK |
| Кратък печат (240 реда) | OK |
| Непрекъснат печат (3000 реда, ~37.5 cm) | OK |
| Windows 11 E2E: `Out-Printer` -> spool -> bridge -> BLE -> хартия | OK |
| IrfanView E2E: графика 384x1000 на A4 "Best fit" -> 1000 реда 1:1 | OK |
| Графика 384x8000 -> 8000 реда (офлайн render тест) | OK |

### Въпроси и отговори

**Работи ли с FunPrint MX06 / FunPrint Mini?** Да - това е тестваното устройство (58 mm, 384 точки, service `0000ae30-...`).
**Трябва ли ми приложението FunPrint на телефона?** Не. Bridge-ът говори директно с принтера по Bluetooth LE.
**Може ли снимки или много дълги screenshot-и?** Да. Подаването на хартия е непрекъснато - височината не е ограничена от страници.
**Печата ли цветно?** Не - директният термопечат е 1-bit черно/бяло; сивите се обработват с контраст и дизеринг.
**Кои Windows версии?** Windows 10 и 11 (x64), PowerShell 5.1+.
**Безплатно ли е?** MIT лиценз - свободно за лична и комерсиална употреба.
**Друг 58 mm "cat printer" клонинг?** Ако има service `0000ae30-...` и същия протокол `0x51 0x78`, вероятно ще работи; провери с `python tests\test_print.py --connect-only`.

### Снимки

![Спецификационна карта: FunPrint MX06 / FunPrint Mini - протокол и пайплайн](photos/spec-card.png)
![Реален печат на графика 384x2000 върху 58 mm термо хартия](photos/print-sample.png)
![Конзола на FunPrintBridge по време на печат от IrfanView](photos/bridge-console.png)

Рекламният банер по-долу е отпечатан на самия MX06 (384 точки, 485 реда) - QR кодът води към страницата:

![Рекламен банер, отпечатан на MX06: FunPrintBridge, печат от всяка Windows програма, QR код и адрес](photos/promo-banner-bg.png)

Реални снимки на принтера (`printer-front.jpg`, `printer-led.jpg`, `print-sample.jpg`, `windows-printer-list.png`) са добре дошли - виж [`photos/README.md`](photos/README.md).

### Откъде да се купи

Всички обяви и търсения са в таб **„Магазин“** на сайта:
[**vladi500k.github.io/FunPrint/bg/shop/**](https://vladi500k.github.io/FunPrint/bg/shop/) (EN: [/shop/](https://vladi500k.github.io/FunPrint/shop/)) -
заедно с какво да провериш преди покупка и информацията за партньорските линкове.

Мостът е разработен и тестван на **FunPrint MX06** (продаван и като **FunPrint Mini**): 58 mm хартия,
384 точки, BLE service `0000ae30-...`. Една обява, която дава принтера заедно с 5 ролки хартия:

- **Flipkart (Индия):** [Milestone MX06 58mm Receipt + Label Thermal Bluetooth Printer + 5pcs Roll](https://www.flipkart.com/milestone-mx06-58mm-receipt-label-thermal-bluetooth-printer-5pcs-roll/p/itm494d199c815c8) - продавач *MilestonePrinters*, 203 dpi, 1000 mAh батерия, автоматичен нож.

<p>
  <img src="photos/marketplace/mx06-shop-4.jpg" alt="FunPrint MX06 в кутията: принтер, 5 ролки термо хартия и USB кабел" width="360">
  <img src="photos/marketplace/mx06-shop-1.jpg" alt="FunPrint MX06, свързан с телефон по Bluetooth" width="360">
</p>

> Линкът е обява на трета страна (маркетплейс) - цената, наличността и доставката се менят, а снимките
> са собственост на продавача (виж [`photos/marketplace/README.md`](photos/marketplace/README.md)).
> Всеки друг 58 mm "cat printer" клонинг с BLE service `0000ae30-...` и протокол `0x51 0x78`
> би трябвало да работи - провери с `python tests\test_print.py --connect-only`.

> **Бележка за поддръжка (affiliate):** страниците „Магазин“ се генерират от `scripts/make_shop.py`.
> Попълни речника `AFFILIATE` там (`amazon_tag`, `flipkart_affid`, `ebay_campid`, `aliexpress_link`) и
> пусни `python scripts\make_shop.py` - линковете получават tracking параметър и
> `rel="sponsored noopener nofollow"`. Страницата винаги показва affiliate disclosure.

### Дарение

FunPrintBridge е безплатен (MIT) и такъв си остава - нищо не е заключено и няма функции зад платена
стена. Ако ти е спестил едно приложение на телефона, един фирмен драйвер или една малка нервна криза,
можеш да пратиш бонус:

| | |
|---|---|
| **Revolut** | [revolut.me/kpacu500](https://revolut.me/kpacu500) - отваря Revolut с попълнен получател |
| **Binance Pay** | [app.binance.com/uni-qr/8aJjj37u](https://app.binance.com/uni-qr/8aJjj37u) (User-a0cd44ae) - или сканирай QR кода отдолу |

<img src="photos/binance-qr.png" alt="Binance Pay QR код за FunPrintBridge (User-a0cd44ae)" width="232" height="328">

Спонсорството не отключва нищо - всичко вече е отключено. То просто кара автора да се усмихне, а
принтера - да отпечата още един касов бон. Принтерът не умее да брои пари, но умее да отпечата бележка
за твоята щедрост.

### Лиценз

MIT - виж [LICENSE](LICENSE).

