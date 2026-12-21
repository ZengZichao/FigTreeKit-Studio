# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 打包配置 — FigTreeKit Studio
#
# 构建:  python -m PyInstaller --noconfirm --distpath dist "FigTreeKit Studio.spec"
# 产物:
#   macOS  : dist/FigTreeKit Studio.app  （.app bundle）
#   Windows: dist/FigTreeKit Studio/FigTreeKit Studio.exe
#   Linux  : dist/FigTreeKit Studio/FigTreeKit Studio
#
# 同一份 spec 兼容 macOS / Windows / Linux；平台差异只出现在：
#   * BUNDLE 段（仅 macOS）
#   * pywebview 的后端 hiddenimports（按平台选择）
#   * 应用图标（macOS .icns / Windows .ico；Linux 可执行文件不嵌图标）

import importlib.util as _ilu
import os as _os
import sys as _sys

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

_IS_MAC = _sys.platform == "darwin"
_IS_WIN = _sys.platform.startswith("win")
_APP_NAME = "FigTreeKit Studio"

# PyInstaller locates modules by walking sys.path, which a PEP 660 editable
# install of figtreekit (a .pth + MetaPathFinder pair) does not expose: with
# core installed editable, collect_submodules() lists the names but every
# "Hidden import 'figtreekit._cli' not found" error follows and the frozen app
# dies on the first generation. Resolve the real source directory through
# importlib -- which does understand editable installs -- and hand that
# directory to the analysis as a search path.
_spec = _ilu.find_spec("figtreekit")
_ftk_parent = _os.path.dirname(_os.path.dirname(_spec.origin))

# 0.1.2 起渲染与生成全部下沉到 figtreekit 核心：core/generator.py 在函数内
# `from figtreekit._cli import main`，core/renderer.py 调用
# `figtreekit._renderer` 并把补丁 JAR 的解析交给核心包。hiddenimports 只写
# 包名只会收进 __init__.py，既不含子模块也不含 figtree_patched.jar，
# 冻结包因此会 ModuleNotFoundError / 找不到 JAR。这里显式收全。
_ftk_hidden = collect_submodules("figtreekit")
_ftk_datas = collect_data_files("figtreekit", includes=["*.jar"])
assert any(m.endswith("_cli") for m in _ftk_hidden), (
    "figtreekit 子模块收集为空：核心库未以可导入形式安装在构建环境中")
assert any(f.endswith(".jar") for f, _ in _ftk_datas), (
    "未收集到 figtreekit 的补丁 JAR")

# pywebview 在函数内动态导入，平台后端由运行时选择；按当前平台收集已安装后端。
def _module_available(name):
    try:
        return _ilu.find_spec(name) is not None
    except (ImportError, AttributeError, ValueError):
        return False

_webview_hidden = ["webview"]
if _IS_MAC:
    _webview_candidates = ["webview.platforms.cocoa"]
elif _IS_WIN:
    _webview_candidates = ["webview.platforms.winforms", "webview.platforms.edgechromium"]
else:
    _webview_candidates = ["webview.platforms.qt", "webview.platforms.gtk"]
for _mod in _webview_candidates:
    if _module_available(_mod):
        _webview_hidden.append(_mod)

# 应用图标：macOS 使用 .icns，Windows 使用 .ico（由同一源图标生成）。
_icon = None
if _IS_MAC and _os.path.exists("assets/icon.icns"):
    _icon = "assets/icon.icns"
elif _IS_WIN and _os.path.exists("assets/icon.ico"):
    _icon = "assets/icon.ico"

a = Analysis(
    ['figtreekit_studio/__main__.py'],
    pathex=[_ftk_parent],
    binaries=[],
    datas=[
        ('figtreekit_studio/static', 'figtreekit_studio/static'),
        ('figtreekit_studio/data', 'figtreekit_studio/data'),
        *_ftk_datas,
    ],
    # webview: pywebview 按平台动态导入，需要显式声明
    # figtreekit: 仅在函数内 import + runpy 动态执行，需要显式声明
    # figtreekit.__main__: runpy.run_module 需要，PyInstaller 默认不打包包级 __main__
    hiddenimports=_webview_hidden + ['PIL', 'PIL.Image'] + _ftk_hidden,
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
    name=_APP_NAME,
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
    icon=_icon,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name=_APP_NAME,
)
if _IS_MAC:
    app = BUNDLE(
        coll,
        name='FigTreeKit Studio.app',
        icon='assets/icon.icns',
        bundle_identifier='com.zengzichao.figtreekit-studio',
        info_plist={
            'CFBundleDisplayName': 'FigTreeKit Studio',
            'CFBundleName': 'FigTreeKit Studio',
            'CFBundleShortVersionString': '0.1.3',
            'CFBundleVersion': '0.1.3',
            'NSHumanReadableCopyright': 'Copyright 2026 Zeng Zichao, GPL-2.0-or-later',
            'NSHighResolutionCapable': True,
            'LSMinimumSystemVersion': '10.15',
            # WKWebView 加载本机回环服务（http://127.0.0.1）
            'NSAppTransportSecurity': {'NSAllowsLocalNetworking': True},
        },
    )
