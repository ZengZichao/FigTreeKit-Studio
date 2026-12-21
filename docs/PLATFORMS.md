# 平台支持说明（Platform Support）

本文档记录 FigTreeKit Studio 在 macOS、Windows 与 Linux 上的支持状态、依赖差异、桌面窗口后端、
打包产物与已知限制。项目入口见 [README.md](../README.md)，架构说明见 [ARCHITECTURE.md](ARCHITECTURE.md)。

> 原则：**只把 CI 或维护者实测验证过的环境写成“支持”**。每条支持声明都对应具体的 CI job 或本地实测记录。

---

## 1. 支持矩阵

| 平台 | 状态 | 分发方式 | 验证依据 |
|---|---|---|---|
| macOS（Apple Silicon） | ✅ 正式支持 | 源码安装 + `FigTreeKit Studio.app`（arm64） | CI `macos-26` 打包并在冻结包内运行 `--smoke-test` |
| macOS（Intel） | ✅ 正式支持 | 源码安装 + `FigTreeKit Studio.app`（x86_64） | CI `macos-15-intel` 打包并在冻结包内运行 `--smoke-test` |
| Linux（x86_64） | ✅ 正式支持 | 源码安装 + `dist/FigTreeKit Studio/`（onedir） | CI `ubuntu-latest` 运行严格模式全量测试与冻结包 `--smoke-test`；本地 Linux 实测记录见第 4 节 |
| Windows（x86_64） | ✅ 正式支持 | 源码安装 + `dist\FigTreeKit Studio\`（onedir） | CI `windows-latest` 运行严格模式全量测试与冻结包 `--smoke-test` |

所有平台都满足同一前置条件：**本机可用的 Java 8+**（`java` 位于 `PATH`）用于调用
`figtree_patched.jar` 渲染；打包产物不内置 JRE。

---

## 2. 依赖与桌面窗口后端

公共运行时依赖（`pyproject.toml` 声明，三平台一致）：

- Python 3.11+（Linux CI 覆盖 3.11 与 3.12；Windows/macOS 打包与测试使用 3.12）
- `figtreekit[render]` 1.1.3+（自动安装；含 Pillow）
- `pywebview` 5.0+（自动安装）

`pywebview` 按平台选择窗口后端，是否需要额外安装的差异如下：

| 平台 | pywebview 后端 | 额外要求 |
|---|---|---|
| macOS | Cocoa / WKWebView | `pyobjc-*` 由 pip 按环境标记自动安装，无需手工处理 |
| Windows | WinForms + WebView2（Edge Chromium） | `pythonnet` 由 pip 自动安装；系统需有 WebView2 Runtime（Windows 10/11 通常已内置） |
| Linux | GTK（PyGObject + WebKit2GTK）或 Qt（QtPy + PyQt6 / PyQt6-WebEngine） | **本项目未声明这些 extra**：GTK 需要系统级 `PyGObject` 与 `WebKit2GTK` 库；Qt 可 `pip install "pywebview[qt]"` 安装对应 wheel |

### 桌面窗口不可用时的行为

任何平台只要 `pywebview` 无法导入或 `webview.start()` 抛出异常：

1. `desktop.run_desktop()` 打印 `pywebview 运行失败: ...` 并返回 `False`；
2. `cli.main()` 自动回退到**浏览器模式**：启动本地 HTTP 服务并调用 `webbrowser.open()`。

浏览器模式下生成、预览、导出全部可用，只有依赖 pywebview 的「浏览…」文件夹选择按钮会隐藏
（`static/app.js` 检测不到 `window.pywebview` 时隐藏该按钮），工作路径需手工填写。
Linux 上仅执行 `pip install .` 时即属于该情形；若需要原生窗口：安装系统 GTK/WebKit2GTK 依赖，
或 `pip install "pywebview[qt]"` 后重试。Linux 冻结包默认同样回退浏览器模式（CI 构建环境未安装
Qt/GTK 后端）。

---

## 3. 分发与打包现状

- 仓库未发布到 PyPI，三平台统一通过源码安装：`pip install .`。
- `FigTreeKit Studio.spec` 是同一份跨平台 PyInstaller 配置，按构建平台自动切换：
  - **macOS**：生成 `dist/FigTreeKit Studio.app`（`BUNDLE` 段、`assets/icon.icns`、`info_plist`、`hiddenincludes webview.platforms.cocoa`）；
  - **Windows**：生成 `dist\FigTreeKit Studio\FigTreeKit Studio.exe`（窗口子系统、`assets/icon.ico`、`webview.platforms.winforms`）；
  - **Linux**：生成 `dist/FigTreeKit Studio/FigTreeKit Studio`（onedir，ELF x86_64）。
- 图标资产：`assets/icon.icns`（macOS）、`assets/icon.ico`（Windows，6 种尺寸）、`assets/icon.png`（1024×1024，源图/通用）。
- 三平台的冻结包均通过 `--smoke-test` 在 CI 中完成完整生成链（服务 → `/api/generate` → Java 渲染）。
- `setup_py2app.py` 为已废弃的 macOS py2app 备选路径，仅存档，不再维护。

---

## 4. 测试与 CI 覆盖

`.github/workflows/ci.yml` 的覆盖：

| Job | Runner | 内容 |
|---|---|---|
| Lint | `ubuntu-latest` | `ruff check`（语法错误与未定义名） |
| Test (py3.11 / py3.12) | `ubuntu-latest` | strict 模式全量 pytest（含端到端生成与渲染） |
| Package smoke test | `macos-26` | PyInstaller 构建 arm64 `.app` + 冻结包 `--smoke-test` |
| Test (Windows, py3.12) | `windows-latest` | strict 模式全量 pytest（含端到端生成与渲染） |
| Package smoke test (Windows) | `windows-latest` | PyInstaller 构建 Windows 冻结包 + `--smoke-test` |
| Package smoke test (Linux) | `ubuntu-latest` | PyInstaller 构建 Linux 冻结包 + `--smoke-test` |
| Package smoke test (macOS Intel) | `macos-15-intel` | PyInstaller 构建 x86_64 `.app` + `--smoke-test` |

本地实测记录（2026-12-21）：Linux x86_64、Python 3.14.7、OpenJDK 21 环境下，
`pip install -e ".[dev]"` 成功；strict 模式全量 pytest 全部通过；
`python -m figtreekit_studio --smoke-test` 输出 `SMOKE TEST PASSED`；
PyInstaller 6.22.3 构建的 `dist/FigTreeKit Studio/` 冻结包 `--smoke-test` 同样通过；
仅装基础依赖时桌面窗口按第 2 节所述回退为浏览器模式。

---

## 5. 已知跨平台限制

1. **导出的 CLI 命令按平台生成**：`core/exporter.py` 的 `export_cli(..., shell=...)` 支持
   `"posix"`（bash/zsh：`\` 续行、`shlex.quote`）与 `"powershell"`（PowerShell：反引号续行、单引号内 `''` 转义）。
   服务端在 `os.name == "nt"` 时自动导出 PowerShell 语法，其余平台导出 POSIX 语法；
   `cmd.exe` 不在支持范围内，Windows 请使用 PowerShell 或改用导出的 JSON 配置（`figtreekit --config`）。
2. **核心库的平台声明**：`figtreekit` 的 classifier 由核心仓库单独维护，尚未声明 Windows；
   Studio CI 已独立验证 Windows 源码与冻结包路径，两者均为纯 Python + Java 渲染。
3. **工作路径占位符**：界面示例为 macOS 风格路径（`/Users/xxx/...`），仅作文案提示，
   在所有平台都可直接输入本机路径。
4. **Windows 窗口模式的子进程控制台**：源码模式下生成与渲染会拉起 `python` / `java` 子进程，
   可能出现短暂控制台窗口；冻结包中 `figtreekit` 生成走进程内执行，但 Java 渲染子进程仍可能闪现窗口。
   不影响功能。
5. **Linux 原生窗口需额外后端**：见第 2 节；未安装时自动使用浏览器模式，功能完整。
6. **Java 需用户自备**：三平台都需要自行安装 Java 8+ 并使其在 `PATH` 中，打包产物不内置 JRE。

---

## 6. 验证命令

```bash
# 通用：安装并运行全量测试（strict）
pip install -e ".[dev]"
FIGTREEKIT_STUDIO_STRICT_TESTS=1 python -m pytest tests/ -v

# 源码模式端到端自检（无需 GUI；需要 java 在 PATH）
python -m figtreekit_studio --smoke-test

# 浏览器模式启动（无桌面后端时自动回退到此模式）
python -m figtreekit_studio --browser

# 当前平台冻结包：构建 + 自检（Makefile 会按 uname 选择产物路径）
make smoke
```

Windows PowerShell 中等价的自检命令：

```powershell
python -m figtreekit_studio --smoke-test
.\dist\FigTreeKit Studio\FigTreeKit Studio.exe --smoke-test
```