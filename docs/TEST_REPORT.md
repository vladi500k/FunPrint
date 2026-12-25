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

## Изводи
- Протоколът на bridge.py работи без промени.
- Събуждането на принтера (бутон) е задължително условие след sleep.
- Advertising UUID (`af30`) се различава от GATT Service UUID (`ae30`) -
  затова детекцията е разширена с `ADV_UUID` + име "MX06".
