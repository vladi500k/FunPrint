# Troubleshooting - FunPrint MX06 / FunPrint Mini

## Принтерът не се открива по Bluetooth (scan: not found)
- Увери се, че принтерът е включен (синя LED свети/мига).
- Натисни бутона за хартия веднъж - принтерите от този клас излизат от
  sleep режим и започват да рекламират.
- Затвори мобилното приложение (FunPrint и др.) - BLE връзката е една:
  ако телефонът е свързан, Windows не може да открие/свърже принтера.
- Провери в Windows Settings > Bluetooth & devices дали MX06 е paired.
- `tests\winrt_connect_test.ps1` показва ConnectionStatus/GATT статус
  директно за сдвоеното устройство (работи дори без реклама).

## "Unreachable" при WinRT теста
- Принтерът спи. Натисни бутона му или го изключи/включи.
- Или е вързан към друг хост (телефон/друга машина).

## Windows не отпечатва нищо
- Провери, че bridge.py работи (`Start_FunPrint.bat` прозорецът е отворен).
- Пусни `fix.ps1` - чисти заседнали print jobs и рестартира Spooler.
- Провери порта:
  ```powershell
  Get-Printer -Name 'FunPrint MX06' | Format-List Name, DriverName, PortName
  ```
- Увери се, че принтерът е избран по подразбиране или ръчно в диалога.

## Ghostscript грешка
- Инсталирай Ghostscript 10.x 64-bit.
- Провери: `Test-Path 'C:\Program Files\gs\gs10.08.1\bin\gswin64c.exe'`.
- Скриптът го търси автоматично в `C:\Program Files\gs` и `(x86)`.

## Печатът е твърде тъмен/светъл
- Корекция в bridge.py: `ImageEnhance.Contrast(...).enhance(1.5)`.
- Командата `AF 00 45` (енергия) - 0x45 е стандартна стойност; може да
  се намали/увеличи за по-светъл/по-тъмен печат.

## Непрекъснат печат (безкрайна хартия)
- Функцията е вградена: всяко изображение се мащабира до 384 px ширина,
  височината е произволна; редовете се стриимват без пауза за "край на
  страница", докато стигне `A1`/`BD` (финал).
- За много дълги strip-ове (напр. 384x3000): `python tests\test_print.py --continuous`.
- Ако принтерът спре в средата на дълъг strip: намали яркостта/плътността
  или увеличи `row_delay` (25 ms -> 30-35 ms).

## Известни проблеми със Spooler
- Ако файлът `spool\print_output.ps` остава заключен:
  `Restart-Service Spooler -Force` (като Administrator).
- Права: `icacls C:\FunPrintBridge\spool /grant Everyone:(OI)(CI)F /T`.
