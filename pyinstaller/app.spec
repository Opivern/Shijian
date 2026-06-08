# pyinstaller/app.spec

import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).parent
sys.path.insert(0, str(ROOT))

from build_targets import get_target

target = get_target(os.environ.get("SHIJIAN_BUILD_TARGET", "win10"))

RES_DIR = ROOT / "resources"
LIC_DIR = ROOT / "licenses"
ICON_PATH = RES_DIR / "logo.ico"
ENTRY_BY_TARGET = {
    "win7": ROOT / "pyinstaller" / "entry_win7.py",
    "win10": ROOT / "pyinstaller" / "entry_win10.py",
}
OPPOSITE_QT_PACKAGE = {
    "pyside2": "PySide6",
    "pyside6": "PySide2",
}


def collect_tree(path: Path, destination: str):
    items = []
    if not path.exists():
        return items
    for item in path.rglob("*"):
        if item.is_file():
            rel = item.relative_to(path).parent.as_posix()
            items.append((str(item), f"{destination}/{rel}"))
    return items


datas = []
datas += collect_tree(RES_DIR, "resources")
datas += collect_tree(LIC_DIR, "licenses")
datas += collect_data_files("opencc", include_py_files=True)

hiddenimports = []
hiddenimports += collect_submodules("opencc")

binaries = []
block_cipher = None

a = Analysis(
    [str(ENTRY_BY_TARGET[target.key])],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[OPPOSITE_QT_PACKAGE[target.qt_backend]],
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
    name=target.artifact_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=str(ICON_PATH) if ICON_PATH.exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    name=target.artifact_name,
)
