# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets'), ('LICENSE', '.'), ('THIRD_PARTY_NOTICES.md', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
# Qt Virtual Keyboard gibt es frei nur unter GPL. Quick, Qml und Pdf werden nicht
# benutzt. PyInstaller nimmt sie nur wegen der Plugins mit.
_NICHT = ('qt6virtualkeyboard', 'qtvirtualkeyboard', 'qt6quick', 'qt6qml', 'qt6pdf', 'qpdf.dll')
a.binaries = [b for b in a.binaries if not b[0].replace('\\','/').rsplit('/', 1)[-1].lower().startswith(_NICHT)]
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='CNCTD.KONTOR',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',
    icon=['assets/cnctd_stock.ico'],
)
