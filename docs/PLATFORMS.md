# 平台支持说明（Platform Support）

本文档记录 FigTreeKit Studio 在各操作系统上的真实验证状态、依赖差异、桌面窗口后端与
已知跨平台限制。项目入口见 [README.md](../README.md)，架构说明见 [ARCHITECTURE.md](ARCHITECTURE.md)。

> 原则：**只把 CI 或维护者实测验证过的环境写成“支持”**。未经实测的平台明确标注为“未验证”，
> 不对外作跨平台支持承诺。

---

## 1. 支持矩阵

| 平台 | 状态 | 分发方式 | 验证依据 |
|---|---|---|---|
| macOS（Apple Silicon） | ✅ 正式支持 | 源码安装 + `FigTreeKit Studio.app`（arm64） | CI `macos-26` 打包并在冻结包内运行 `--smoke-test` |
| macOS（Intel） | ⚠️ 未验证 | 仅源码安装可尝试 | 无 Intel 产物与 CI 覆盖；当前 `.app` 为 arm64 |
| Linux | ⚠️ 源码可用，正式支持未声明 | 仅源码安装 | CI `ubuntu-latest` 运行静态检查与全部单元/集成测试；原生窗口需额外 GUI 后端（见第 2 节） |
| Windows | ❌ 未验证 | 仅源码安装可尝试 | 无 CI 覆盖、无打包配置、无实测记录 |

所有平台都满足同一前置条件：**本机可用的 Java 8+**（`java` 位于 `PATH`）用于调用
`figtree_patched.jar` 渲染；`.app` 不内置 JRE。

---

## 2. 依赖与桌面窗口后端

公共运行时依赖（`pyproject.toml` 声明，三平台一致）：

- Python 3.11+（CI 覆盖 3.11 与 3.12）
- `figtreekit[render]` 1.1.3+（自动安装；含 Pillow）
- `pywebview` 5.0+（自动安装）

`pywebview` 按平台选择窗口后端，是否需要额外安装的差异如下：

| 平台 | pywebview 后端 | 额外要求 |
|---|---|---|
| macOS | Cocoa / WKWebView | `pyobjc-*` 由 pip 按环境标记自动安装，无需手工处理 |
| Windows | WinForms + WebView2（Edge Chromium） | `pythonnet` 由 pip 自动安装；系统需有 WebView2 Runtime（Windows 10/11 通常已内置） |
| Linux | GTK（PyGObject + WebKit2GTK）或 Qt（QtPy + PyQt6 / PyQt6-WebEngine） | **本项目未声明这些 extra**：GTK 需要系统级 `PyGObject` 与 `WebKit2GTK` 库；Qt 可 `pip install "pywebview[qt]"` 安装对应 wheel（`pyside6` 等 extra 亦可） |

### Linux 上的实际行为（已实测）

仅执行 `pip install .` 时，Linux 上 `pywebview` 可以导入但没有可用的 GUI 后端：

1. `desktop.run_desktop()` 捕获 `webview.start()` 抛出的 `WebViewException`，打印
   `pywebview 运行失败: ...` 并返回 `False`；
2. `cli.main()` 自动回退到**浏览器模式**：启动本地 HTTP 服务并调用 `webbrowser.open()`。

浏览器模式下生成、预览、导出全部可用，只有依赖 pywebview 的「浏览…」文件夹选择按钮会隐藏
（`static/app.js` 检测不到 `window.pywebview` 时隐藏该按钮），工作路径需手工填写。
若需要原生窗口：安装系统 GTK/WebKit2GTK 依赖，或 `pip install "pywebview[qt]"` 后重试。

---

## 3. 分发与打包现状

- 仓库未发布到 PyPI，三平台目前统一通过源码安装：`pip install .`。
- `dist/` 中现有的 `FigTreeKit Studio.app` 与同名目录产物均为 **macOS arm64**（Mach-O）。
- `FigTreeKit Studio.spec` 是 **macOS 专属**的 PyInstaller 配置：
  - `BUNDLE` 段（仅 macOS 可用）、`assets/icon.icns`、`info_plist`（含 `LSMinimumSystemVersion` 10.15）；
  - `hiddenimports` 写死 `webview.platforms.cocoa`。
- 仓库没有 Windows（`.ico`、windowed `.exe`）或 Linux（AppImage / deb 等）的打包配置与产物。
- `setup_py2app.py` 为已废弃的 macOS py2app 备选路径，仅存档，不再维护。

---

## 4. 测试与 CI 覆盖

`.github/workflows/ci.yml` 的现有覆盖：

| Job | Runner | 内容 |
|---|---|---|
| Lint | `ubuntu-latest` | `ruff check`（语法错误与未定义名） |
| Test (py3.11 / py3.12) | `ubuntu-latest` | strict 模式全量 pytest（含端到端生成与渲染） |
| Package smoke test | `macos-26` | PyInstaller 构建 `.app` + 冻结包 `--smoke-test` |

- **Linux**：由 Ubuntu CI 持续验证源码路径，被测代码中没有任何平台专属分支。
- **macOS**：由打包 job 在真实 macOS runner 上验证冻结产物。
- **Windows**：没有任何 CI job。

本地实测记录（非 CI 门禁，2026-12-21）：Linux x86_64、Python 3.14.7、OpenJDK 21 环境下，
`pip install -e ".[dev]"` 成功；strict 模式全量 pytest 全部通过；
`python -m figtreekit_studio --smoke-test` 输出 `SMOKE TEST PASSED`；
仅装基础依赖时桌面窗口按第 2 节所述回退为浏览器模式。

---

## 5. 已知跨平台限制

1. **导出的 CLI 命令是 POSIX shell 语法**：`core/exporter.py` 使用 `shlex.quote`（单引号）与
   `\` 续行，Windows PowerShell / cmd 不能原样粘贴运行。跨平台复现请使用导出的 JSON 配置
   （`figtreekit --config`），或按目标 shell 语法调整。
2. **核心库的平台声明**：`figtreekit` 的 classifier 只声明 macOS 与 POSIX Linux，未声明 Windows；
   其文本读写显式使用 UTF-8，不依赖系统默认编码。
3. **工作路径占位符**：界面示例为 macOS 风格路径（`/Users/xxx/...`），仅作文案提示，
   在所有平台都可直接输入本机路径。
4. **Windows 未验证风险点**：以窗口模式运行时，非冻结路径会为生成与渲染拉起
   `python` / `java` 子进程，可能出现短暂控制台窗口；桌面窗口后端依赖 WebView2 Runtime。
   这些行为均未实测。
5. **Java 需用户自备**：三平台都需要自行安装 Java 8+ 并使其在 `PATH` 中，打包产物不内置 JRE。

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
```