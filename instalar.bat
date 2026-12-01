@echo off
chcp 65001 >nul
echo ====================================
echo Instalador - Agenda Telefonica v1.0
echo ====================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python no está instalado
    echo Descarga Python desde: https://www.python.org
    pause
    exit /b 1
)

echo ✓ Python detectado

REM Crear entorno virtual
echo.
echo Creando entorno virtual...
if exist .venv (
    echo ✓ Entorno virtual ya existe
) else (
    python -m venv .venv
    echo ✓ Entorno virtual creado
)

REM Activar entorno virtual
echo.
echo Activando entorno virtual...
call .venv\Scripts\activate.bat

REM Instalar dependencias
echo.
echo Instalando dependencias...
pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt

echo.
echo ====================================
echo ✓ Instalación completada
echo ====================================
echo.
echo Para ejecutar la aplicación, usa:
echo   python main_gui.py
echo.
pause