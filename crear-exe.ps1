# Script para crear el ejecutable de Bitácora Trading
# Ejecutar este script en PowerShell para generar el .exe automáticamente

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  CREAR EJECUTABLE BITÁCORA TRADING" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar si Python está instalado
Write-Host "1. Verificando Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "   ✓ Python encontrado: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Error: Python no está instalado" -ForegroundColor Red
    Write-Host "   Descarga Python desde: https://www.python.org/downloads/" -ForegroundColor Yellow
    Read-Host "Presiona Enter para salir"
    exit 1
}

# Instalar PyInstaller
Write-Host ""
Write-Host "2. Instalando PyInstaller..." -ForegroundColor Yellow
pip install pyinstaller --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✓ PyInstaller instalado correctamente" -ForegroundColor Green
} else {
    Write-Host "   ✗ Error al instalar PyInstaller" -ForegroundColor Red
    Read-Host "Presiona Enter para salir"
    exit 1
}

# Limpiar builds anteriores
Write-Host ""
Write-Host "3. Limpiando builds anteriores..." -ForegroundColor Yellow
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
}
if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
}
if (Test-Path "*.spec") {
    Remove-Item -Force "*.spec"
}
Write-Host "   ✓ Limpieza completada" -ForegroundColor Green

# Crear el ejecutable
Write-Host ""
Write-Host "4. Creando el ejecutable..." -ForegroundColor Yellow
Write-Host "   (Esto puede tardar un minuto...)" -ForegroundColor Gray

pyinstaller --onefile --name "Bitacora-Trading" launcher.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✓ Ejecutable creado correctamente" -ForegroundColor Green
} else {
    Write-Host "   ✗ Error al crear el ejecutable" -ForegroundColor Red
    Read-Host "Presiona Enter para salir"
    exit 1
}

# Copiar el ejecutable al directorio actual
Write-Host ""
Write-Host "5. Copiando ejecutable..." -ForegroundColor Yellow
if (Test-Path "dist\Bitacora-Trading.exe") {
    Copy-Item "dist\Bitacora-Trading.exe" "." -Force
    Write-Host "   ✓ Ejecutable copiado a: $(Get-Location)\Bitacora-Trading.exe" -ForegroundColor Green
} else {
    Write-Host "   ✗ No se encontró el ejecutable" -ForegroundColor Red
    Read-Host "Presiona Enter para salir"
    exit 1
}

# Resumen
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  ✓ PROCESO COMPLETADO" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "El ejecutable está listo en:" -ForegroundColor White
Write-Host "  $(Get-Location)\Bitacora-Trading.exe" -ForegroundColor Yellow
Write-Host ""
Write-Host "Para usarlo:" -ForegroundColor White
Write-Host "  1. Haz doble clic en Bitacora-Trading.exe" -ForegroundColor Gray
Write-Host "  2. El programa iniciará Docker y abrirá la aplicación" -ForegroundColor Gray
Write-Host ""
Write-Host "IMPORTANTE:" -ForegroundColor Red
Write-Host "  - Docker Desktop debe estar instalado" -ForegroundColor Yellow
Write-Host "  - El .exe debe estar en la misma carpeta que" -ForegroundColor Yellow
Write-Host "    docker-compose.yml y los demás archivos" -ForegroundColor Yellow
Write-Host ""

Read-Host "Presiona Enter para salir"
