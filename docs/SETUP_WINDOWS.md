# Setup под Windows за друг потребител (FunPrint MX06 / FunPrint Mini)

Цел: всяка програма в Windows да може да печата на MX06 през Bluetooth.

## 1. Предварителни изисквания
1. Windows 10/11 с работещ Bluetooth адаптер.
2. Python 3.10+ - https://www.python.org/downloads/ (инсталирай с "Add to PATH").
3. Ghostscript 10.x - https://ghostscript.com/releases/gsdnld.html
4. Сдвоен принтер MX06 в Windows Settings > Bluetooth & devices
   (включи принтера, задръж бутона докато светне синя LED, потърси "MX06").

## 2. Инсталация на проекта
```powershell
cd C:\
git clone https://github.com/<USER>/FunPrintBridge.git
cd FunPrintBridge
python -m pip install -r requirements.txt
```
Или без git: копирай папката ръчно в `C:\FunPrintBridge`.

## 3. Задаване на Print-to-File порта и принтера
Отвори PowerShell (Administrator) в `C:\FunPrintBridge`:
```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```
`install.ps1` прави следното:
1. Създава папка `C:\FunPrintBridge\spool` (ако липсва).
2. Регистрира принтер "FunPrint MX06" с драйвер "Microsoft PS Class Driver"
   и порт = `C:\FunPrintBridge\spool\print_output.ps`.
3. Дава права на `Everyone` върху spool папката.
4. Проверява Ghostscript и Python зависимостите.

## 4. Стартиране
```powershell
Start_FunPrint.bat
```
Остави прозореца отворен (или използвай Task Scheduler за автозапуск).
Bridge.py наблюдава `spool\print_output.ps` и печата през BLE.

## 5. Печат от програма
- В която и да е програма: Print -> избери **FunPrint MX06**.
- За да видиш печат без отваряне на програма:
```powershell
"Hello MX06" | Out-Printer -Name "FunPrint MX06"
```

## 6. Автозапуск (Task Scheduler)
Task Scheduler -> Create Task -> Trigger: At logon -> Action:
`C:\FunPrintBridge\Start_FunPrint.bat` (Start in: `C:\FunPrintBridge`).

## 7. Непрекъснат (безкрайно дълъг) печат
- Печат на всяка програма: изображението/документът се мащабира до 384 px
  ширина, височината е произволна - хартията се подава непрекъснато.
- За многостранични документи: всяка страница се изпраща последователно.
- За супер-дълъг strip (screenshot и др.): използвай test_print.py --continuous
  или подари изображение директно към принтера.

## 8. Проверка
```powershell
python tests\scan_test.py          # вижда ли се MX06
python tests\winrt_connect_test.ps1 # сдвоено устройство + GATT статус (PowerShell)
python tests\test_print.py --connect-only
python tests\test_print.py         # кратък тестов печат
```
