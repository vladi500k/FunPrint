# FunPrintBridge - one-click Windows setup
# Registers the "FunPrint MX06" printer on a Print-to-File port.
# Run as Administrator: powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = 'Stop'

$PrinterName = 'FunPrint MX06'
$SpoolDir    = 'C:\FunPrintBridge\spool'
$PortFile    = Join-Path $SpoolDir 'print_output.ps'
$DriverName  = 'Microsoft PS Class Driver'

Write-Host '=== FunPrintBridge install ===' -ForegroundColor Cyan

# 1. Spool folder
New-Item -ItemType Directory -Force -Path $SpoolDir | Out-Null
icacls $SpoolDir /grant 'Everyone:(OI)(CI)F' /T | Out-Null
Write-Host "[OK] Spool dir: $SpoolDir"

# 2. Ensure driver
$drv = Get-PrinterDriver -Name $DriverName -ErrorAction SilentlyContinue
if (-not $drv) {
    Add-PrinterDriver -Name $DriverName -ErrorAction SilentlyContinue
    Write-Host "[OK] Driver added: $DriverName"
} else {
    Write-Host "[OK] Driver present: $DriverName"
}

# 3. Create local file port (print-to-file)
$port = Get-PrinterPort -Name $PortFile -ErrorAction SilentlyContinue
if (-not $port) {
    Add-PrinterPort -Name $PortFile -ErrorAction SilentlyContinue
    Write-Host "[OK] Port added: $PortFile"
} else {
    Write-Host "[OK] Port present: $PortFile"
}

# 4. Create or update printer
$prn = Get-Printer -Name $PrinterName -ErrorAction SilentlyContinue
if ($prn) {
    Set-Printer -Name $PrinterName -DriverName $DriverName -PortName $PortFile
    Write-Host "[OK] Printer updated: $PrinterName"
} else {
    Add-Printer -Name $PrinterName -DriverName $DriverName -PortName $PortFile
    Write-Host "[OK] Printer created: $PrinterName"
}

# 5. Defaults for reliable PS output
rundll32 printui.dll,PrintUIEntry /Xs /n "$PrinterName" attributes -EnableBidi 2>$null | Out-Null

# 6. Dependency checks
$gs = Get-ChildItem 'C:\Program Files\gs\gs*\bin\gswin64c.exe' -ErrorAction SilentlyContinue |
      Select-Object -First 1
if ($gs) { Write-Host "[OK] Ghostscript: $($gs.FullName)" }
else { Write-Warning 'Ghostscript not found - install from https://ghostscript.com/releases/gsdnld.html' }

$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    Write-Host "[OK] Python: $($py.Source)"
    python -c "import bleak, PIL, pymupdf; print('[OK] Python deps: bleak, Pillow, PyMuPDF')" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Warning 'Missing deps - run: python -m pip install -r requirements.txt'
    }
} else {
    Write-Warning 'Python not found in PATH - install Python 3.10+ first'
}

Write-Host "`nDONE. Start the bridge: Start_FunPrint.bat" -ForegroundColor Green
