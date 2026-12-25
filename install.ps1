<#
.SYNOPSIS
    FunPrintBridge - one-click Windows setup for the FunPrint MX06 / FunPrint Mini printer.

.DESCRIPTION
    Registers the virtual printer "FunPrint MX06" on a print-to-file port
    (C:\FunPrintBridge\spool\print_output.ps), creates the spool folder and
    checks the dependencies (Python + bleak/Pillow/PyMuPDF, Ghostscript).

    Run as Administrator:
        powershell -ExecutionPolicy Bypass -File .\install.ps1

    Uninstall the printer registration:
        powershell -ExecutionPolicy Bypass -File .\install.ps1 -Uninstall

.PARAMETER PrinterName
    Printer name to register. Default: "FunPrint MX06".

.PARAMETER SpoolDir
    Folder that receives the PostScript spool file.
    Default: C:\FunPrintBridge\spool.

.PARAMETER Uninstall
    Removes the printer and the print-to-file port (keeps files).

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\install.ps1
    powershell -ExecutionPolicy Bypass -File .\install.ps1 -Uninstall

.NOTES
    Exit codes: 0 = OK, 1 = not Administrator, 2 = failed.
#>
[CmdletBinding()]
param(
    [string]$PrinterName = 'FunPrint MX06',
    [string]$SpoolDir    = 'C:\FunPrintBridge\spool',
    [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'
$PortFile   = Join-Path $SpoolDir 'print_output.ps'
$DriverName = 'Microsoft PS Class Driver'

function Write-Step([string]$Msg) { Write-Host $Msg -ForegroundColor Cyan }
function Write-Ok([string]$Msg)   { Write-Host "[OK]   $Msg" -ForegroundColor Green }
function Write-Warn2([string]$Msg){ Write-Host "[WARN] $Msg" -ForegroundColor Yellow }

function Test-Admin {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    (New-Object Security.Principal.WindowsPrincipal($id)).IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator)
}

if (-not (Test-Admin)) {
    Write-Host '[ERROR] Run this script as Administrator (right click -> Run as administrator).' -ForegroundColor Red
    exit 1
}

Write-Host ''
Write-Host '=== FunPrintBridge installer ===' -ForegroundColor Cyan
Write-Host "     printer: $PrinterName"
Write-Host "     port:    $PortFile"
Write-Host ''

# ---------------------------------------------------------------- uninstall
if ($Uninstall) {
    Write-Step '[1/2] Removing printer registration...'
    $prn = Get-Printer -Name $PrinterName -ErrorAction SilentlyContinue
    if ($prn) {
        Remove-Printer -Name $PrinterName
        Write-Ok "Printer removed: $PrinterName"
    } else {
        Write-Ok "Printer not present: $PrinterName"
    }

    Write-Step '[2/2] Removing print-to-file port...'
    $port = Get-PrinterPort -Name $PortFile -ErrorAction SilentlyContinue
    if ($port) {
        Remove-PrinterPort -Name $PortFile
        Write-Ok "Port removed: $PortFile"
    } else {
        Write-Ok "Port not present: $PortFile"
    }

    Write-Host ''
    Write-Host 'Uninstall done (spool files and the repository are kept).' -ForegroundColor Green
    exit 0
}

# ---------------------------------------------------------------- 1. spool dir
Write-Step '[1/5] Spool folder...'
New-Item -ItemType Directory -Force -Path $SpoolDir | Out-Null
icacls $SpoolDir /grant 'Everyone:(OI)(CI)F' /T | Out-Null
Write-Ok "Spool dir ready: $SpoolDir"

# ---------------------------------------------------------------- 2. driver
Write-Step '[2/5] PostScript Class Driver...'
$drv = Get-PrinterDriver -Name $DriverName -ErrorAction SilentlyContinue
if (-not $drv) {
    Add-PrinterDriver -Name $DriverName -ErrorAction SilentlyContinue
    Write-Ok "Driver added: $DriverName"
} else {
    Write-Ok "Driver present: $DriverName"
}

# ---------------------------------------------------------------- 3. port
Write-Step '[3/5] Print-to-file port...'
$port = Get-PrinterPort -Name $PortFile -ErrorAction SilentlyContinue
if (-not $port) {
    Add-PrinterPort -Name $PortFile -ErrorAction SilentlyContinue
    Write-Ok "Port added: $PortFile"
} else {
    Write-Ok "Port present: $PortFile"
}

# ---------------------------------------------------------------- 4. printer
Write-Step '[4/5] Printer registration...'
$prn = Get-Printer -Name $PrinterName -ErrorAction SilentlyContinue
if ($prn) {
    Set-Printer -Name $PrinterName -DriverName $DriverName -PortName $PortFile
    Write-Ok "Printer updated: $PrinterName"
} else {
    Add-Printer -Name $PrinterName -DriverName $DriverName -PortName $PortFile
    Write-Ok "Printer created: $PrinterName"
}
rundll32 printui.dll,PrintUIEntry /Xs /n "$PrinterName" attributes -EnableBidi 2>$null | Out-Null

# ---------------------------------------------------------------- 5. deps
Write-Step '[5/5] Dependency check...'
$gs = Get-ChildItem 'C:\Program Files\gs\gs*\bin\gswin64c.exe' -ErrorAction SilentlyContinue |
      Select-Object -First 1
if ($gs) {
    Write-Ok "Ghostscript: $($gs.FullName)"
} else {
    Write-Warn2 'Ghostscript not found - install from https://ghostscript.com/releases/gsdnld.html (or: winget install ArtifexSoftware.GhostScript)'
}

$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    Write-Ok "Python: $($py.Source)"
    python -c "import bleak, PIL, pymupdf; print('[OK]   Python deps: bleak, Pillow, PyMuPDF')" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Warn2 'Missing Python deps - run: python -m pip install -r requirements.txt'
    }
} else {
    Write-Warn2 'Python not found in PATH - install Python 3.10+ first (https://www.python.org/downloads/)'
}

$mx = Get-PnpDevice -FriendlyName '*MX06*' -ErrorAction SilentlyContinue
if ($mx) {
    Write-Ok "Bluetooth device paired: $($mx.FriendlyName -join ', ')"
} else {
    Write-Warn2 'MX06 is not paired yet - Settings -> Bluetooth & devices -> Add device (press the printer button first)'
}

Write-Host ''
Write-Host 'DONE.' -ForegroundColor Green
Write-Host 'Next steps:'
Write-Host '  1) cd C:\FunPrintBridge'
Write-Host '  2) Start_FunPrint.bat        (keeps the bridge running)'
Write-Host '  3) "Hello MX06" | Out-Printer -Name "FunPrint MX06"'
Write-Host ''
Write-Host 'Docs: docs\SETUP_WINDOWS.md  |  Troubleshooting: docs\TROUBLESHOOTING.md' -ForegroundColor DarkGray
