# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['setuptools', 'pkg_resources', '_distutils_hack'],
    noarchive=False,
    optimize=0,
)
# Qt Virtual Keyboard gibt es frei nur unter GPL. Quick, Qml und Pdf werden nicht
# benutzt. PyInstaller nimmt sie nur wegen der Plugins mit.
_NICHT = ('qt6virtualkeyboard', 'qtvirtualkeyboard', 'qt6quick', 'qt6qml', 'qt6pdf', 'qpdf.dll',
          # KONTOR nutzt kein Netz. PyInstaller nimmt sonst OpenSSL aus fremden Programmen im PATH.
          'qopensslbackend', 'libcrypto-3-x64', 'libssl-3-x64')
a.binaries = [b for b in a.binaries if not b[0].replace('\\','/').rsplit('/', 1)[-1].lower().startswith(_NICHT)]
# DarkGarden ist eine GPL-Schrift aus reportlab. KONTOR benutzt sie nicht.
a.datas = [d for d in a.datas if 'darkgarden' not in d[0].lower()]
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CNCTD.KONTOR',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',
    icon=['assets/cnctd_stock.ico'],
)
# Programmordner statt einer exe: Die Qt-DLLs bleiben austauschbar (LGPL-3.0).
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='CNCTD.KONTOR')
