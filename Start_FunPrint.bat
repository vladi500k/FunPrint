@echo off
title FunPrint Mini (MX06)
chcp 65001 >nul
cd /d "%~dp0"

where py >nul 2>&1
if %errorlevel%==0 (set "PYRUN=py -3") else (set "PYRUN=python")

%PYRUN% -u "%~dp0bridge.py"
echo.
echo Bridge stopped. Press any key to close this window.
pause >nul
