@echo off
title BitDefender Report Analyzer
chcp 65001 >nul
echo.
echo ========================================
echo  BitDefender Report Analyzer
echo ========================================
echo.
echo Verificando dependencias...

python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    echo Instale o Python 3.7+ antes de continuar.
    pause
    exit /b 1
)

echo Python encontrado!
echo.
echo Verificando bibliotecas necessarias...

python -c "import pandas, openpyxl" >nul 2>&1
if errorlevel 1 (
    echo Instalando dependencias...
    pip install -r "%~dp0requirements.txt"
    if errorlevel 1 (
        echo ERRO: Falha na instalacao das dependencias!
        pause
        exit /b 1
    )
)

echo Dependencias OK!
echo.
echo Iniciando o sistema...
echo.

REM Usa PowerShell para lidar com caminhos UNC
powershell -ExecutionPolicy Bypass -Command "Set-Location '%~dp0'; python analisador.py"

if errorlevel 1 (
    echo.
    echo ERRO: Falha ao executar o sistema!
    pause
)