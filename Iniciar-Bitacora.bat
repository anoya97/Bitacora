@echo off
chcp 65001 >nul
title Bitácora Trading - Launcher

echo ==========================================
echo   BITÁCORA TRADING - LAUNCHER
echo ==========================================
echo.

REM Ejecutar el .exe
if exist "Bitacora-Trading.exe" (
    echo Iniciando aplicación...
    start "" "Bitacora-Trading.exe"
) else (
    echo ERROR: No se encontró Bitacora-Trading.exe
    echo.
    echo Por favor, ejecuta primero crear-exe.ps1 para generar el ejecutable.
    echo.
    pause
)
