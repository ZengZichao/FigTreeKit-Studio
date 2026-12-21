# 架构说明（Architecture）

本文档描述 FigTreeKit Studio 的系统结构、请求链路、模块职责与必须保持的设计不变量。
项目入口与安装说明见 [README.md](../README.md)；平台支持细节见 [PLATFORMS.md](PLATFORMS.md)。

---

## 1. 定位与设计原则

FigTreeKit Studio 是 [`figtreekit`](https://pypi.org/project/figtreekit/) 的**薄前端**：

1. **薄前端**：界面层（HTML/CSS/JS）不做业务逻辑，只负责采集参数、调用本地 HTTP 接口与展示结果。
2. **核心零改动**：参数映射、`.nex` 生成、配色/折叠、渲染与外观后处理全部委托给 `figtreekit` 核心库。
3. **可复现性优先**：界面预览与导出命令共用同一份参数映射（`params.to_cli_args`），
   导出的 CLI 命令可逐字复现界面所见。
4. **默认安全**：服务只绑定回环地址，无鉴权；所有外部输入（HTTP 请求体）都经过尺寸、路径与参数校验。

---

## 2. 系统总览

```
┌────────────────────────────────────────────────────────────┐
│  桌面窗口（pywebview 原生窗口）或系统浏览器（--browser 回退）  │
│  static/index.html + app.js + style.css（中英双语 i18n）      │
└───────────────────────────┬────────────────────────────────┘
                            │ HTTP JSON，127.0.0.1 回环
┌───────────────────────────▼────────────────────────────────┐
│  server.py — ThreadingHTTPServer                            │
│    GET  /               静态页面                             │
│    GET  /static/<file>  静态资源（realpath 防穿越）           │
│    GET  /api/health     环境检查（Java / JAR / figtreekit）   │
│    POST /api/generate   完整生成链路                          │
└───────┬───────────────────┬─────────────────┬──────────────┘
        │                   │                 │
   core/params.py     core/generator.py  core/renderer.py   core/exporter.py
   ParamSpec +        参数 → .nex         .nex → 图片        CLI 命令 + JSON 配置
   to_cli_args         （figtreekit）     （java -jar JAR）
```

---

## 3. 一次生成请求的完整链路

`POST /api/generate` 由 `server._handle_generate` 依次执行：

1. **参数解析**：`ParamSpec.from_dict(params_dict)` 过滤未知字段，得到类型化参数对象。
2. **工作路径校验**：`work_dir` 为必填项；不存在则尝试创建，不可写返回 `work_dir_invalid`。
3. **生成 `.nex`**（`core/generator.generate_nex`）：
   - 树文本来自前端提交的 `tree_text`，服务端不按路径读取本地树文件；
   - 用户指定工作目录时，产物写入 `work_dir/ftk_session_<会话ID>/run_<随机8位>/`，避免覆盖；
     未指定时使用系统临时目录，并在请求结束后清理；
   - 写入 `input.tre`，拼出 `to_cli_args(params)` 对应的参数列表；
   - 常规模式：`subprocess.run([sys.executable, "-m", "figtreekit", ...])`；
   - 冻结模式（`sys.frozen`）：`_run_figtreekit_inprocess()` 通过 `runpy` 在进程内执行
     `figtreekit` CLI（`sys.argv` 注入 + 标准输出捕获），并用模块级锁串行化。
4. **渲染图片**（`core/renderer.render`）：
   - `locate_jar()` 优先使用 `figtreekit` 包内的权威 JAR，回退到 Studio 包内 `data/figtree_patched.jar`；
   - `check_java()` 解析 `java -version` 并强制 Java 8+；
   - 调用 `figtreekit.render_with_figtree()`（内部 `java -jar` 并做背景色/前景色后处理），
     结果以 base64 data URI 返回，支持 PNG / PDF / SVG / JPEG。
5. **导出**（`core/exporter`）：`export_cli` 复用 `to_cli_args` 生成等效命令，
   `export_config` 由 `to_config_dict` 生成 JSON 配置。服务端按平台选择 shell 语法：
   `os.name == "nt"` 时导出 PowerShell（反引号续行、单引号内 `''` 转义），其余导出
   POSIX shell（`\` 续行、`shlex.quote`），并在响应中通过 `command_shell` 标明。
6. **响应与清理**：返回 `{ok, image, command, command_shell, config_json, work_dir}`；异常统一转换为
   带 `error_key`（前端 i18n 错误码）与 `error_detail` 的 JSON。

---

## 4. 模块职责

| 路径 | 职责 |
|---|---|
| `figtreekit_studio/cli.py` | 控制台入口：`--browser`、`--no-window`、`--port`、`--host`、`--allow-remote-bind`、`--smoke-test`；桌面失败时回退浏览器模式 |
| `figtreekit_studio/desktop.py` | pywebview 原生窗口；暴露 `_StudioApi.select_folder()` 文件夹选择器；窗口关闭时停止服务 |
| `figtreekit_studio/server.py` | 标准库 `ThreadingHTTPServer`；静态资源、健康检查、`/api/generate`；绑定地址校验与安全响应头 |
| `figtreekit_studio/core/params.py` | `ParamSpec` 参数 schema；`to_cli_args` / `to_config_dict` 映射的**单一事实来源** |
| `figtreekit_studio/core/generator.py` | 参数 → `figtreekit` → `.nex`；冻结包进程内执行与超时/锁保护 |
| `figtreekit_studio/core/renderer.py` | `.nex` → 图片；JAR 定位、Java 版本检查、错误映射 |
| `figtreekit_studio/core/exporter.py` | 参数 → 可复制的 CLI 命令（POSIX / PowerShell）与 JSON 配置 |
| `figtreekit_studio/static/` | 纯 HTML/CSS/JS 界面与中英双语词典，无构建步骤 |
| `figtreekit_studio/data/figtree_patched.jar` | 随包分发的渲染后端回退副本（与核心库副本字节一致） |

---

## 5. 设计不变量与对应防线

| 不变量 | 实现位置 | 守卫测试 |
|---|---|---|
| 界面、生成器、导出命令共用同一参数映射 | `core/params.py::to_cli_args` | `tests/test_exporter.py`、`tests/test_params.py` |
| 导出命令可逐字复现界面结果 | `core/exporter.py::export_cli` | `tests/test_exporter.py::TestReplayEquivalence` |
| 导出命令按平台使用正确的 shell 转义与续行 | `core/exporter.py::export_cli`、`server.py` | `tests/test_exporter.py::TestShellSpecificSyntax` |
| 渲染逻辑只来自核心库，前端不持有样式逻辑 | `core/renderer.py`、`core/generator.py` | `tests/test_hardening.py`（JAR 副本 SHA-256 一致） |
| 冻结包内不依赖 `sys.executable` 作为解释器 | `core/generator.py::_run_figtreekit_inprocess` | `tests/test_generator_frozen.py` + CI `--smoke-test` |
| 默认只监听回环地址 | `server.resolve_bind_host` | `tests/test_hardening.py` |
| 静态资源无路径穿越 | `server._read_static`（`realpath` + 前缀校验） | `tests/test_hardening.py` |
| 请求体上限 20 MB、CSP 等安全响应头 | `server.StudioHandler` | `tests/test_hardening.py` |
| 参数以列表传给 subprocess，不经过 shell | `core/generator.py`、`figtreekit._renderer` | `tests/test_exporter.py`、`tests/test_generator.py` |
| 界面 i18n 词典与页面 `data-i18n` 完整对应 | `static/app.js`、`static/index.html` | `tests/test_i18n_static.py` |
| 版本号跨 8 个文件一致 | 见 [CONTRIBUTING.md](../CONTRIBUTING.md#发版流程) | `tests/test_version_consistency.py` |
| 文档相对链接、锚点与中英文 README 结构一致 | 见 [CONTRIBUTING.md](../CONTRIBUTING.md#文档规范) | `tests/test_docs_consistency.py` |

---

## 6. 冻结打包机制

`FigTreeKit Studio.spec` 使用同一份 PyInstaller 配置构建三平台产物，平台差异在 spec 内分支处理：

- 入口为 `figtreekit_studio/__main__.py`，数据文件包含 `static/`、`data/` 以及
  `collect_data_files("figtreekit", includes=["*.jar"])`；
- `collect_submodules("figtreekit")` 收全核心子模块（冻结包内通过 `runpy` 动态执行）；
- `hiddenimports` 按平台声明已安装的 pywebview 后端（macOS `webview.platforms.cocoa`，
  Windows `winforms` / `edgechromium`，Linux 已安装时的 `qt` / `gtk`）；
- macOS 走 `BUNDLE` 段生成 `dist/FigTreeKit Studio.app`（写入 `CFBundleIdentifier`、版本号、
  `LSMinimumSystemVersion` 10.15 与本地网络访问声明，图标 `assets/icon.icns`）；
- Windows 生成 `dist\FigTreeKit Studio\FigTreeKit Studio.exe`（窗口子系统，图标 `assets/icon.ico`）；
- Linux 生成 `dist/FigTreeKit Studio/FigTreeKit Studio`（onedir）。

冻结运行时的差异只在两处：

1. `generator.py` 检测到 `sys.frozen` 后改为进程内执行 `figtreekit` CLI；
2. `renderer.py` 通过核心库定位内置 JAR 与 Python 依赖。

CI 在四个冻结包 job 中分别构建并运行 `--smoke-test`：

```bash
# macOS（Apple Silicon 与 Intel 路径相同）
"./dist/FigTreeKit Studio.app/Contents/MacOS/FigTreeKit Studio" --smoke-test
# Linux
"./dist/FigTreeKit Studio/FigTreeKit Studio" --smoke-test
# Windows（PowerShell，窗口子系统需用 Start-Process -Wait 取退出码）
Start-Process -FilePath ".\dist\FigTreeKit Studio\FigTreeKit Studio.exe" -ArgumentList '--smoke-test' -Wait -PassThru
```

`--smoke-test` 会在冻结包内启动服务、请求 `/api/health`、`POST /api/generate`，校验返回的
PNG data URI 与工作目录产物，然后清理临时目录退出。

---

## 7. 前端与 i18n

- `static/index.html` 只包含结构与 `data-i18n` / `data-i18n-ph` / `data-i18n-title` 标记；
- `static/app.js` 内置 `zh` / `en` 两套词典，切换时写入 `localStorage`，首次按
  `navigator.language` 选择；错误信息通过后端返回的 `error_key` 本地化；
- `static/logo.svg` 为黑白灰极简系统发育树，同时是应用图标（`assets/icon.icns` / `icon.ico` / `icon.png`）的来源；
- 无打包器、无框架、无构建步骤，浏览器直接加载。

---

## 8. 已知边界

- **JSON 配置的能力边界**：`--auto-color`（自动配色）与 `--collapse-rank` / `--collapse-style`
  （分类折叠）在 `figtreekit` 中属于 clade 操作，JSON schema 无对应简单键，因此 `export_config`
  不包含这三项；完整复现须使用导出的 CLI 命令。
- **CLI 导出语法**：按运行平台导出 POSIX shell 或 PowerShell 语法；`cmd.exe` 不支持，
  Windows 用户请使用 PowerShell 或导出的 JSON 配置，详见 [PLATFORMS.md](PLATFORMS.md)。
- **分类学映射文件**：界面控件当前禁用（控件内提示文案保持不变）。
- **平台打包产物**：macOS 为 `.app`（arm64 / x86_64），Windows 与 Linux 为 onedir 目录；
  各平台的桌面后端与已知限制见 [PLATFORMS.md](PLATFORMS.md)。

---

## 9. 测试布局

| 测试 | 关注点 |
|---|---|
| `tests/test_params.py` | 参数枚举、默认值、CLI / JSON 映射 |
| `tests/test_exporter.py` | 导出命令、引号转义、POSIX / PowerShell 语法、回放等价 |
| `tests/test_generator.py` / `tests/test_generator_frozen.py` | 生成链路、冻结模式、超时与锁 |
| `tests/test_renderer.py` | JAR 缺失、Java 版本、渲染错误 |
| `tests/test_cli.py` / `tests/test_desktop.py` | 入口分支、桌面窗口与浏览器回退 |
| `tests/test_e2e_smoke.py` | 端到端服务请求 |
| `tests/test_hardening.py` | 安全边界、JAR 一致性、许可证文件特征 |
| `tests/test_i18n_static.py` | 前端静态资源与 i18n 完整性 |
| `tests/test_strict_mode.py` | strict 模式的跳过即失败行为 |
| `tests/test_version_consistency.py` | 版本号与引用元数据一致性、覆盖率门槛单一来源 |
| `tests/test_docs_consistency.py` | 文档链接/锚点与中英文 README 结构一致性 |