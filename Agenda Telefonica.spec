# -*- mode: python ; coding: utf-8 -*-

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
