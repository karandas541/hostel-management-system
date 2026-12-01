# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect all dynamic data files from packages that load resources dynamically
package_datas = []
for pkg in ['flet', 'reportlab', 'matplotlib']:
    package_datas.extend(collect_data_files(pkg))

added_files = [
    ('assets', 'assets'),
    ('.flet_client', 'flet'),
] + package_datas

# Collect all submodules across our modules and third-party libraries
submodules_to_collect = [
    'services',
    'flet_views',
    'analytics',
    'utils',
    'reportlab',
]

collected_hidden = set([
    'app_flet',
    'database',
    'config',
    'sqlite3',
    'bcrypt',
    'flet',
    'flet_desktop',
    'flet_web',
    'PIL',
    'PIL.Image',
    'PIL.ImageDraw',
    'PIL.ImageFont',
    'xlsxwriter',
    'matplotlib',
    'pandas',
    'numpy',
])

for pkg in submodules_to_collect:
    collected_hidden.update(collect_submodules(pkg))

for sub in collect_submodules('flet'):
    if not sub.startswith('flet.testing'):
        collected_hidden.add(sub)

hidden_imports = sorted(list(collected_hidden))

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=added_files,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['fastapi', 'uvicorn', 'watchfiles'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='HostelERP',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets\\icon.ico'],
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='HostelERP',
)
