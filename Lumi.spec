# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve()
WEB_DIR = ROOT / "lumi" / "ui" / "web"

piper_datas, piper_binaries, piper_hiddenimports = collect_all("piper")
onnx_datas, onnx_binaries, onnx_hiddenimports = collect_all("onnxruntime")

a = Analysis(
    [str(ROOT / "lumi" / "__main__.py")],
    pathex=[str(ROOT)],
    binaries=[*piper_binaries, *onnx_binaries],
    datas=[(str(WEB_DIR), "lumi/ui/web"), (str(ROOT / "THIRD_PARTY_NOTICES.md"), "."), (str(ROOT / "LICENSE"), "."), *piper_datas, *onnx_datas],
    hiddenimports=[
        "PySide6.QtMultimedia",
        "PySide6.QtNetwork",
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "piper",
        "onnxruntime",
        *piper_hiddenimports,
        *onnx_hiddenimports,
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
    [],
    exclude_binaries=True,
    name="Lumi",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="Lumi",
)
