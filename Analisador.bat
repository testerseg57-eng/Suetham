@echo off
chcp 65001 >nul
set "SCRIPT_DIR=%~dp0"
powershell -ExecutionPolicy Bypass -NoProfile -Command "Set-Location '%SCRIPT_DIR%'; python -c 'import pandas,openpyxl' 2>$null; if ($LASTEXITCODE -ne 0) { pip install -r requirements.txt }; python analisador.py"
