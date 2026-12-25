$printerName = "FunPrint MX06"
$spoolDir = "C:\FunPrintBridge\spool"
$portPath = "$spoolDir\print_output.ps"

Write-Host "=== ДИАГНОСТИКА НА ПЕЧАТА ЗА IRFANVIEW ===" -ForegroundColor Cyan

# 1. Проверка дали има заседнали задачи в опашката на Windows
$jobs = Get-PrintJob -PrinterName $printerName -ErrorAction SilentlyContinue
if ($jobs) {
    Write-Host "[ОТКРИТ ПРОБЛЕМ] В опашката на '$printerName' има заседнали задачи:" -ForegroundColor Yellow
    $jobs | Format-Table Id, DocumentName, JobStatus, Size
    Write-Host "Изчистване на заседналите задачи..." -ForegroundColor Cyan
    $jobs | Remove-PrintJob -ErrorAction SilentlyContinue
} else {
    Write-Host "[OK] Опашката на принтера е празна." -ForegroundColor Green
}

# 2. Проверка какъв драйвер ползва принтерът в момента
$printer = Get-Printer -Name $printerName -ErrorAction SilentlyContinue
Write-Host "[INFO] Текущ драйвер: $($printer.DriverName) | Порт: $($printer.PortName)" -ForegroundColor Gray

# 3. Опит за намиране на по-съвместим PostScript драйвер за IrfanView (напр. MS Publisher Color Printer)
$pubDriver = "Microsoft Publisher Color Printer"
if (-not (Get-PrinterDriver -Name $pubDriver -ErrorAction SilentlyContinue)) {
    Add-PrinterDriver -Name $pubDriver -ErrorAction SilentlyContinue
}

if (Get-PrinterDriver -Name $pubDriver -ErrorAction SilentlyContinue) {
    Write-Host "[FIX] Смяна на драйвера на '$pubDriver' (най-съвместим с IrfanView)..." -ForegroundColor Cyan
    Set-Printer -Name $printerName -DriverName $pubDriver
} else {
    Write-Host "[INFO] Оставям '$($printer.DriverName)', но изключвам двупосочната поддръжка..." -ForegroundColor Yellow
}

# 4. Настройка на принтера да печата директно към файла (Disable Bidirectional Support & Spooling tweaks)
rundll32 printui.dll,PrintUIEntry /Xs /n "$printerName" attributes -EnableBidi

# 5. Рестарт на Print Spooler и права върху папката
icacls $spoolDir /grant "Everyone:(OI)(CI)F" /T | Out-Null
Restart-Service -Name Spooler -Force

Write-Host "`n[ГОТОВО] Сега отворете IrfanView -> Ctrl+P -> изберете '$printerName' и натиснете Print!" -ForegroundColor Green

