# FunPrint MX06 (Mini) - Спецификации / Specifications

## Хардуер / Hardware
| Параметър | Стойност |
|---|---|
| Модел | FunPrint MX06 (търговско име "FunPrint Mini") |
| Тип | Портативен BLE термопринтер (photo/receipt) |
| Технология | Директен термопечат (Direct Thermal) |
| Ширина на хартията | 58 mm |
| Ширина на печат | 48 mm (384 dots) |
| Резолюция | 203 dpi (8 dots/mm) |
| Интерфейс | Bluetooth LE (GATT), без класически SPP |
| Захранване | Вградена Li-ion батерия, micro-USB заряд |
| Рязане | Няма нож (непрекъсната хартия) |
| Непрекъснат печат | Да - произволна дължина (streaming по редове) |

## BLE GATT профил
| Елемент | UUID |
|---|---|
| Service | `0000ae30-0000-1000-8000-00805f9b34fb` |
| Advertising UUID (scan) | `0000af30-0000-1000-8000-00805f9b34fb` |
| Write characteristic | `0000ae01-0000-1000-8000-00805f9b34fb` |
| Notify characteristic | `0000ae02-0000-1000-8000-00805f9b34fb` |
| Допълнителни | ae03(w), ae04(n), ae05(ind), ae10(rw), service ae3a: ae3b(w), ae3c(n) |

## Софтуерна архитектура (Windows)
```
[Windows app] -> print -> [Printer "FunPrint MX06"]
                            (Microsoft PS Class Driver)
                            port = C:\FunPrintBridge\spool\print_output.ps
                                    |
                                    v
                          bridge.py (watcher)
                            |  Ghostscript: .ps -> .pdf
                            |  PyMuPDF: .pdf -> images
                            |  Pillow: images -> 384px 1-bit rows
                            v
                          BLE GATT -> MX06 printer
```

## Съвместимост
- Windows 10 / Windows 11
- Python 3.10+ (тествано на 3.12.10)
- Ghostscript 10.x (gswin64c)
- Всички програми, които могат да печатат към PostScript принтер
  (Notepad, IrfanView, Word, браузъри, PDF четец и др.)

## Известни ограничения
- 1-bit черно-бял печат (grayscale чрез dithering няма при текущата
  обработка - разчита се на contrast)
- BLE единичен клиент: ако телефонът е свързан, Windows не може да се върже
- Принтерът спи след неактивност - първото свързване може да отнеме
  допълнително време или да изисква натискане на бутона за хартия
