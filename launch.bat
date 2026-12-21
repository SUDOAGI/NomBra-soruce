@echo off
setlocal
cd /d "%~dp0"
if exist "NomBra.exe" (start "" "%~dp0NomBra.exe" & exit /b 0)
py -3.12 main.py %*
