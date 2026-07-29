# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for the Ronaldo Desktop Pet.
# Build with:  pyinstaller RonaldoPet.spec
#
# Produces a single-file windowed EXE in the ./dist folder:  dist/RonaldoPet.exe

import sys
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

hidden = []
if sys.platform.startswith("win"):
    # make sure the win32 window-collision modules are bundled
    hidden += ["win32gui", "win32con", "win32api"]

a = Analysis(
    ['pet.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets', 'assets'),   # bundle all sprite PNGs
    ],
    hiddenimports=hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'scipy', 'PIL'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='RonaldoPet',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # no console window (GUI app)
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',
)
