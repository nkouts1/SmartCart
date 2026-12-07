@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0scripts\SmartCart.ps1" -Action Backup
if errorlevel 1 pause
