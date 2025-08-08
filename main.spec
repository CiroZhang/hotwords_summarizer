# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['code\\main.py'],
    pathex=[],
    binaries=[],
    datas=[('config.json', '.'), ('提示词模板', '提示词模板'), ('测试模型提示词', '测试模型提示词'), ('测试模型复回内容', '测试模型复回内容')],
    hiddenimports=[],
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
    name='main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
