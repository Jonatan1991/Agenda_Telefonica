#!/usr/bin/env python3
"""
Script para construir el ejecutable de Agenda Telefonica
Uso: python build.py
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def limpiar():
    """Elimina carpetas de build previas"""
    print("Limpiando builds previos...")
    for carpeta in ['build', 'dist']:
        if os.path.exists(carpeta):
            shutil.rmtree(carpeta)
            print(f"  ✓ {carpeta}/ eliminado")

def crear_spec():
    """Crea el archivo .spec con configuración óptima"""
    print("\nCreando Agenda Telefonica.spec...")

    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['main_gui.py'],
    pathex=[],
    binaries=[],
    datas=[('style/app.qss', 'style'), ('agendaIcon.png', '.')],
    hiddenimports=[
        'PySide6',
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'openpyxl',
        'openpyxl.worksheet',
        'openpyxl.workbook',
        'openpyxl.utils',
        'openpyxl.styles',
        'openpyxl.drawing',
        'openpyxl.worksheet.table',
        'zipfile',
        'xml.etree.ElementTree'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Agenda Telefonica',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    icon=['agendaIcon.png'],
)
'''

    with open('Agenda Telefonica.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    print("  ✓ Agenda Telefonica.spec creado")

def instalar_dependencias():
    """Instala PyInstaller y Pillow"""
    print("\nInstalando dependencias de build...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'PyInstaller', 'Pillow', '-q'])
    print("  ✓ Dependencias instaladas")

def construir_exe():
    """Construye el ejecutable"""
    print("\nConstruyendo ejecutable (esto puede tomar ~2 minutos)...")
    resultado = subprocess.run(
        [sys.executable, '-m', 'PyInstaller', 'Agenda Telefonica.spec', '--clean'],
        capture_output=True,
        text=True
    )

    if resultado.returncode == 0:
        print("  ✓ Ejecutable construido exitosamente")
        return True
    else:
        print("  ❌ Error al construir ejecutable")
        print(resultado.stderr)
        return False

def verificar_exe():
    """Verifica que el ejecutable existe"""
    exe_path = Path('dist') / 'Agenda Telefonica.exe'
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"\n✓ Ejecutable listo: {exe_path} ({size_mb:.1f} MB)")
        return True
    else:
        print(f"\n❌ Error: No se encontró {exe_path}")
        return False

def main():
    print("=" * 50)
    print("Build Agenda Telefonica v1.0.0")
    print("=" * 50)

    try:
        limpiar()
        instalar_dependencias()
        crear_spec()
        if construir_exe():
            verificar_exe()
            print("\n✓ Build completado")
        else:
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
