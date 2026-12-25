# TEST REPORT - FunPrintBridge (MX06)

Дата: 2026-12-25 · Машина: Windows 11, Python 3.12.10

## Среда
| Компонент | Резултат |
|---|---|
| Python | 3.12.10 OK |
| bleak | 3.1.0 OK |
| Pillow | 12.1.1 OK |
| PyMuPDF | 2.2 OK |
| Ghostscript | 10.08.1 (`C:\Program Files\gs\gs10.08.1`) OK |
| Принтери в Windows | FunPrint MX06, FunPrint Mini (порт: `C:\FunPrintBridge\spool\print_output.ps`) |

## Тестове

### T1 - paired устройство в Windows (PnP)
- `Get-PnpDevice -FriendlyName MX06`: Status OK, `BTHLE\DEV_F11209BDCBD9`
- Адрес: `F1:12:09:BD:CB:D9`, последно активно: 21.12.2026

### T2 - BLE сканиране (преди събуждане)
- 6 опита × (4s scan + connect) → **not found** (принтерът беше в sleep)
- WinRT: `ConnectionStatus: Disconnected`, GATT `Unreachable`

### T3 - BLE сканиране (след натискане на бутона)
- **MX06 открит**: `F1:12:09:BD:CB:D9`, RSSI **-49 dBm**
- Advertising UUID: `0000af30-0000-1000-8000-00805f9b34fb`

### T4 - GATT връзка (connect_test.py)
```
Service 0000ae30-... : ae01 (write-wo-resp), ae02 (notify), ae03 (w),
                       ae04 (notify), ae05 (indicate), ae10 (r/w)
Service 0000ae3a-... : ae3b (w), ae3c (notify)
RESULT: READY FOR PRINT
```
Notify subscribe: OK

### T5 - кратък печат (240 реда, tests/test_print.py)
```
Connecting to F1:12:09:BD:CB:D9, sending 240 rows...
PRINT DONE
```
Резултат: **OK** - тестов шаблон върху термо хартия.

### T6 - непрекъснат дълъг печат (3000 реда, --continuous)
```
Connecting to F1:12:09:BD:CB:D9, sending 3000 rows...
PRINT DONE
```
Резултат: **OK** - ~37.5 cm непрекъсната термо хартия без прекъсване
(75 s редове + 30 × 200 ms паузи). Потвърждава "безкрайно дълъг" печат:
височината на изображението не е ограничена - редовете се стриймват.

### T7 - E2E: Windows печат -> spool -> bridge -> BLE -> хартия
```powershell
'Hello MX06 E2E test - FunPrintBridge' | Out-Printer -Name 'FunPrint MX06'
```
```
--- ЗАСЕЧЕН НОВ ДОКУМЕНТ ЗА ПЕЧАТ ---
[INFO] Конвертиране на 41074 байта в PDF чрез Ghostscript...
[2/3] MX06 е открит [F1:12:09:BD:CB:D9] (Сигнал: -67 dBm)
[3/3] Свързан! Изпращане на данни към принтера...
 -> Печат на страница 1/1 (40 реда)...
[ГОТОВО] Разпечатано успешно!
```
Резултат: **OK** - реален Windows печат стигна до термо хартията.

## Открити и поправени бъгове при тестовете
1. **UnicodeEncodeError (cp1252)** при пренасочен stdout (лог файл) ->
   `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` в bridge.py.
2. **Landscape heuristic**: широк и нисък текстов блок (367x39 px) се
   завърташе на 90° и ставаше 3613 реда -> условие `w > h*1.2 and h >= 120`.
3. **Дубликати bridge процеси**: watcher.pyw проверява `active.lock`, но
   никой не го създаваше -> bridge вече обновява `active.lock` (heartbeat)
   всяка итерация на main loop.

## Изводи
- Протоколът на bridge.py работи.
- Събуждането на принтера (бутон) е задължително условие след sleep.
- Advertising UUID (`af30`) се различава от GATT Service UUID (`ae30`) -
  затова детекцията е разширена с `ADV_UUID` + име "MX06".
- Windows -> spool -> Ghostscript -> PyMuPDF -> BLE -> хартия: пълен цикъл OK.
