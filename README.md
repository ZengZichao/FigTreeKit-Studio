# FigTreeKit Studio

[![CI](https://github.com/ZengZichao/FigTreeKit-Studio/actions/workflows/ci.yml/badge.svg)](https://github.com/ZengZichao/FigTreeKit-Studio/actions/workflows/ci.yml)
[![License: GPL-2.0-or-later](https://img.shields.io/badge/License-GPL--2.0--or--later-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![Stage: Alpha](https://img.shields.io/badge/stage-alpha-orange.svg)](CHANGELOG.md)
[![ORCID](https://img.shields.io/badge/ORCID-0000--0001--6553--970X-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0000-0001-6553-970X)

> 桌面应用 · 可视化调参 · 实时预览 · 可复现脚本导出

FigTreeKit Studio 是 [`figtreekit`](https://pypi.org/project/figtreekit/) 的可视化前端。
它提供图形界面调参、实时 PNG 预览、等效 CLI 命令与 JSON 配置导出，
让非编程的生物学家、审稿人也能快速样式化系统发育树，同时保持完全可复现性。

[🇬🇧 English](README_EN.md) · 🇨🇳 中文

**v0.1.3 — 当前发布版本**

- 🖥️ **独立桌面应用**：原生窗口运行（pywebview），不依赖浏览器；桌面窗口不可用时自动回退浏览器模式
- 🌐 **中英文双语界面**：一键切换（右上角 `EN / 中文`），自动记忆，首次按系统语言选择
- 🌿 **SVG 矢量 Logo**：黑白灰配色的极简系统发育树（`static/logo.svg`），同步用作应用图标
- ♿ **无障碍设计**：WCAG AA 对比度、`aria-live` 状态播报、键盘焦点管理
- 🔒 **安全加固**：路径穿越防护、CSP 安全头、请求体大小上限

**设计原则**：薄前端（前端零业务逻辑）+ 核心零改动（直接复用 figtreekit）+
可复现性优先（GUI 所见 = 命令行所得）。

## 目录

- [功能特性](#功能特性)
- [平台支持](#平台支持)
- [安装](#安装)
- [快速开始](#快速开始)
- [导出即复现](#导出即复现)
- [架构](#架构)
- [项目结构](#项目结构)
- [开发与测试](#开发与测试)
- [文档索引](#文档索引)
- [许可证](#许可证)
- [安全](#安全)
- [贡献](#贡献)
- [引用](#引用)

---

## 功能特性

### 当前版本（v0.1.3）
- ✅ 桌面应用：原生窗口（pywebview），窗口不可用时自动回退浏览器模式
- ✅ 中英文双语界面，一键切换并记忆
- ✅ SVG 矢量 Logo（黑白灰极简风）+ 同源应用图标
- ✅ 树输入：粘贴 Newick/Nexus 文本或上传文件
- ✅ 布局：rectilinear / polar / radial
- ✅ 末端标签显隐 + 径向对齐
- ✅ 外观：背景色、前景色、分支线宽、字体/字号/样式/标签色
- ✅ 按分类级别自动配色（`--auto-color`）
- ✅ 按分类级别折叠（`--collapse-rank` + cartoon/collapse 样式）
- ✅ 刻度轴 + 比例尺
- ✅ 节点/分支标签显隐与属性
- ✅ 极坐标参数（角度范围/根角度）
- ✅ 矩形树曲率
- ✅ 图例显隐与位置
- ✅ 实时 PNG/SVG/PDF/JPEG 预览
- ✅ 导出等效 CLI 命令 + JSON 配置
- ✅ 控制台入口 `figtreekit-studio`

---

## 平台支持

| 平台 | 状态 | 说明 |
|------|------|------|
| macOS（Apple Silicon） | ✅ 正式支持 | CI 构建 arm64 `.app` 并在冻结包内运行 `--smoke-test` |
| macOS（Intel） | ✅ 正式支持 | CI 在 `macos-15-intel` 构建 x86_64 `.app` 并运行 `--smoke-test` |
| Linux（x86_64） | ✅ 正式支持 | CI 运行严格模式全量测试与冻结包 `--smoke-test`；原生窗口需可选 Qt/GTK 后端，否则自动回退浏览器模式 |
| Windows（x86_64） | ✅ 正式支持 | CI 运行严格模式全量测试与冻结包 `--smoke-test`；原生窗口依赖系统 WebView2 Runtime |

- 三平台均支持源码安装；macOS 提供 `.app`，Windows / Linux 提供 onedir 冻结包（由 `FigTreeKit Studio.spec` 按平台生成）。
- 所有平台渲染时均需本机可用的 **Java 8+**（`java` 位于 `PATH`），打包产物不内置 JRE。
- 各平台依赖差异、桌面窗口后端与已知限制详见 [docs/PLATFORMS.md](docs/PLATFORMS.md)。

---

## 安装

FigTreeKit Studio **未发布到 PyPI**，请从本仓库安装（分发包名为
`figtreekit-studio`，会自动拉取核心库 `figtreekit`）：

```bash
git clone https://github.com/ZengZichao/FigTreeKit-Studio.git
cd FigTreeKit-Studio
pip install .
```

也可下载源码归档 <https://github.com/ZengZichao/FigTreeKit-Studio/archive/refs/tags/v0.1.3.tar.gz>。
本前端已在 Zenodo 存档：v0.1.3 版本 DOI <https://doi.org/10.5281/zenodo.25476823>，
concept DOI <https://doi.org/10.5281/zenodo.22766959>（始终指向最新归档版本）；
v0.1.2 的版本 DOI 为 <https://doi.org/10.5281/zenodo.22977933>。核心库 `figtreekit` 另行存档。

**运行时依赖**：
- Python 3.11+
- Java 8 及以上（JRE/JDK，用于渲染；启动时读取并检查 `java -version` 报告的版本）
- `figtreekit[render]` 1.1.3+（自动安装；`[render]` 提供渲染后外观处理所需的 Pillow）
- `pywebview` 5.0+（自动安装，提供原生桌面窗口）

> ⚠️ 本项目处于 Alpha 阶段，API 和界面可能随版本迭代调整。

---

## 快速开始

### 启动

```bash
figtreekit-studio                    # 原生桌面窗口（默认，不依赖浏览器）
figtreekit-studio --browser          # 改用系统浏览器打开
figtreekit-studio --no-window        # 仅启动服务，不打开任何界面
figtreekit-studio --port 9000 --browser
python -m figtreekit_studio          # 等效入口
```

冻结包入口：macOS 双击 `FigTreeKit Studio.app`；Windows 运行 `dist\FigTreeKit Studio\FigTreeKit Studio.exe`；
Linux 运行 `dist/FigTreeKit Studio/FigTreeKit Studio`，同样为原生窗口（不可用时回退浏览器），无需命令行启动服务。

### 首次渲染

1. 在左侧表单粘贴 Newick/Nexus 树文本（或上传 `.tre/.nwk/.nex` 文件）。
2. 调整布局、外观、分类学、刻度轴等参数。
3. 点击「⚡ 生成预览 + 导出脚本」。
4. 右侧实时显示渲染预览图。
5. 右下角显示等效 CLI 命令与 JSON 配置，可一键复制。

> 首次使用时如果 Java 不可用或 JAR 缺失，界面会给出明确指引（跟随界面语言）。
> 可点击右上角「环境检测」按钮检查。

### 语言切换

界面右上角 **`EN` / `中文`** 按钮可随时切换全部界面文案（表单标签、按钮、提示、错误信息）。
选择会写入 `localStorage` 并在下次启动时保持；首次启动按系统语言自动选择。

---

## 导出即复现

Studio 导出的 CLI 命令与 generator 实际执行的完全一致（共用 `params.to_cli_args` 单一事实来源）：

```bash
python -m figtreekit input.tre -o output.nex --force \
  --layout polar --tip-labels-hide --set polarLayout.alignTipLabels=false --background-color '#FAFAFA' --branch-width 2.0 --auto-color phylum --scale-axis-show \
  --render output.png --render-format PNG --render-width 1600 --render-height 1000
```

对应 JSON 配置（可直接 `figtreekit --config` 消费）：

```json
{
  "layout.layoutType": "POLAR",
  "tipLabels.isShown": false,
  "polarLayout.alignTipLabels": false,
  "appearance.backgroundColour": "#FAFAFA",
  "appearance.branchLineWidth": 2.0,
  "scaleAxis.isShown": true,
  "scaleBar.isShown": false
}
```

> **JSON 配置能力边界**：自动配色（`--auto-color`）与分类折叠（`--collapse-rank` / `--collapse-style`）
> 属于 figtreekit 的 clade 操作，在 CLI 中是独立开关，在配置 schema 中没有对应的简单键。
> 因此 **JSON 配置不包含这三项**，仅 CLI 命令可完整复现含配色/折叠的结果。
> 若需完整复现，请始终以导出的 CLI 命令为准。

> **命令行语法提示**：导出命令自动匹配运行平台——macOS / Linux 导出 POSIX shell 语法
> （bash/zsh，`\` 续行），Windows 导出 PowerShell 语法（反引号 `` ` `` 续行，单引号内用 `''` 转义）。
> `cmd.exe` 不在支持范围内，Windows 请使用 PowerShell，或改用导出的 `--config` JSON 配置。
> 下列为 POSIX 语法示例；Windows 上同一组参数会以 PowerShell 形式导出：

```powershell
python -m figtreekit input.tre -o output.nex --force `
  --layout polar --tip-labels-hide --set polarLayout.alignTipLabels=false --background-color '#FAFAFA' --branch-width 2.0 --auto-color phylum --scale-axis-show `
  --render output.png --render-format PNG --render-width 1600 --render-height 1000
```

---

## 架构

```
桌面窗口 (pywebview 原生窗口，可选 --browser 回退)
    │ HTTP (JSON, 仅本机回环)
    ▼
FigTreeKit Studio 后端 (Python)
  ┌──────────┐  ┌───────────┐  ┌──────────┐
  │ params   │  │ generator │  │ renderer │
  │ (schema) │  │ (→.nex)   │  │ (→png)   │
  └──────────┘  └───────────┘  └──────────┘
                     │               │
                     ▼               ▼
               figtreekit      figtree_patched.jar
               (CLI/API)       (java -jar)
```

所有生成/渲染逻辑复用 figtreekit，Studio 自身不含任何业务逻辑。
冻结打包（.app）时 generator 自动切换为进程内执行 figtreekit CLI。
详细链路、模块职责与设计不变量见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。

---

## 项目结构

```
FigTreeKit-Studio/
├── README.md / README_EN.md   # 中英文入口文档
├── CONTRIBUTING.md            # 贡献指南、门禁与发版流程
├── CHANGELOG.md               # 变更记录（Keep a Changelog）
├── SECURITY.md                # 安全政策与漏洞报告
├── NOTICE                     # 授权声明与第三方组件清单
├── CITATION.cff               # 机器可读引用元数据
├── docs/
│   ├── ARCHITECTURE.md        # 架构、模块职责与设计不变量
│   └── PLATFORMS.md           # 平台支持矩阵与已知限制
├── figtreekit_studio/
│   ├── __init__.py
│   ├── __main__.py            # python -m figtreekit_studio
│   ├── cli.py                 # 控制台入口（桌面窗口 / --browser / --no-window）
│   ├── desktop.py             # pywebview 原生桌面窗口
│   ├── server.py              # HTTP 服务（仅 127.0.0.1）
│   ├── core/
│   │   ├── params.py          # 参数 schema + UI↔figtreekit 映射
│   │   ├── generator.py       # 参数 → figtreekit → .nex（冻结时进程内执行）
│   │   ├── renderer.py        # .nex → png/pdf/svg/jpeg
│   │   └── exporter.py        # 参数 → CLI 命令 + JSON 配置
│   ├── static/                # index.html / app.js / style.css / logo.svg
│   └── data/
│       └── figtree_patched.jar # 随包分发（回退副本）
├── tests/                     # 单元 / 静态 / 端到端 / 文档一致性测试
├── assets/
│   ├── icon.icns              # macOS 应用图标
│   ├── icon.ico               # Windows 应用图标（6 种尺寸）
│   └── icon.png               # 1024×1024 通用图标源图
├── FigTreeKit Studio.spec     # PyInstaller 跨平台打包配置（.app / onedir）
├── setup_py2app.py            # 已废弃的 py2app 备选方案（仅存档，不再维护）
├── Makefile
├── pyproject.toml
└── .github/                   # CI / Release 工作流与 Issue / PR 模板
```

---

## 开发与测试

```bash
pip install -e ".[dev]"
make check          # 静态检查 + 全部测试
make test-strict    # 以 CI 的严格模式运行：出现任何被跳过的用例即判失败
```

`make test-strict` 与 CI 一致：**出现任何 skip 即判失败**。这是有意为之——
静默跳过等于什么都没验却显示通过。

| 层级 | 内容 |
|------|------|
| 单元 | `params.to_cli_args` / `to_config_dict` 映射正确 |
| 单元 | exporter 与 generator 共用同一映射（无漂移） |
| 单元 | renderer JAR 缺失/超时错误处理 |
| 单元 | 两份 `figtree_patched.jar` 副本的 SHA-256 一致（防漂移） |
| 单元 | 冻结包进程内执行、CLI 入口与桌面窗口回退逻辑 |
| 静态 | logo.svg / i18n 词典 / 页面 data-i18n 完整性 |
| 静态 | 文档相对链接可解析、中英文 README 结构一致 |
| 静态 | 版本号跨 8 个文件一致（见 `tests/test_version_consistency.py`） |
| 端到端 | 启动 server → POST Newick → 返回合法 PNG base64 |
| 端到端 | 冻结包内 `--smoke-test` 跑通完整生成链（CI 中执行） |

CI 覆盖：Linux 上 Python 3.11 与 3.12（与 `requires-python = ">=3.11"` 一致）的严格模式全量测试；
Windows 上 Python 3.12 的严格模式全量测试；以及 macOS（Apple Silicon 与 Intel）、Windows、Linux
四个平台的 PyInstaller 冻结包 `--smoke-test`。三平台支持矩阵因此全部由 CI 实测支撑。

构建当前平台冻结包：`make smoke`（自动先执行 `make build`，再在冻结包内跑 `--smoke-test`；详见 [CONTRIBUTING.md](CONTRIBUTING.md#构建与打包)）。
`setup_py2app.py` 对应的 py2app 路径已废弃，仅为存档保留。

---

## 文档索引

| 文档 | 内容 |
|------|------|
| [README.md](README.md) / [README_EN.md](README_EN.md) | 项目入口：特性、安装、快速开始、文档导航 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 开发环境、本地门禁、代码约束、提交规范、发版与文档维护规则 |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | 架构总览、请求链路、模块职责、设计不变量与冻结包机制 |
| [docs/PLATFORMS.md](docs/PLATFORMS.md) | 三平台支持矩阵、桌面窗口后端差异与已知限制 |
| [CHANGELOG.md](CHANGELOG.md) | 版本变更记录（Keep a Changelog 格式） |
| [SECURITY.md](SECURITY.md) | 漏洞报告渠道、支持版本与攻击面说明 |
| [NOTICE](NOTICE) | 授权声明、第三方组件清单与许可证核查结论 |
| [CITATION.cff](CITATION.cff) | 机器可读引用元数据 |

---

## 许可证

本项目以 **GPL-2.0-or-later** 授权。详见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE) 顶部的授权声明。

### 第三方组件与许可证核查

`figtree_patched.jar` 内嵌的 FigTree v1.4.4 源码头部声明为 **GPL-2.0-or-later**
（上游仓库未单置顶层 `LICENSE`；JAR 内随附的 Apache-2.0 文本属于 Batik / XML Commons 组件，
并非 FigTree 自身许可证）。iText 采用 **AGPL-3.0**；本项目 GPL-2.0-or-later 允许接收方按
GPL-3.0 使用，而 GPL-3.0 与 AGPL-3.0 之间有明确兼容路径（AGPL-3.0 §13），因此含 iText 的
JAR 可按 GPL-2.0-or-later / AGPL-3.0 组合条款分发；在严格合规环境中可将整体视作
GPL-3.0 / AGPL-3.0 项目。

JAR 的 SHA-256、修改的四个 Java 源文件及 `figtreekit --setup-figtree` 重建流程见
[NOTICE](NOTICE) 与核心仓库 [ZengZichao/FigTreeKit](https://github.com/ZengZichao/FigTreeKit)。
该核查为工程记录，不构成正式法律意见。

---

## 安全

发现安全问题请勿开公开 Issue，参见 [SECURITY.md](SECURITY.md)。

---

## 贡献

欢迎提交 Issue 和 Pull Request。开始之前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，其中包含
开发环境、提交前门禁、代码约束、提交信息规范与文档维护规则。核心要求：

- 提交前运行 `make check` 且全部通过
- 遵循现有代码风格（Python：`from __future__ import annotations`；JS：vanilla，无构建步骤）
- 不修改 `params.to_cli_args` 的单一事实来源设计
- 引入或修改第三方组件时同步更新 [NOTICE](NOTICE)

---

## 引用

FigTreeKit Studio 基于 [`figtreekit`](https://pypi.org/project/figtreekit/) 构建。若你在研究中使用了 FigTreeKit（或其可视化前端 FigTreeKit Studio），请引用**你实际使用的软件与版本**：

**核心库 `figtreekit`**（版本号与版本 DOI 请成对填写为你实际使用的版本）：

> Zeng Z., Wang Y. (2026). *FigTreeKit: A Python toolkit for programmatic FigTree styling,
> taxonomy-aware clade auditing, and phylogenetic tree rendering* (Version ⟨版本⟩) [计算机程序].
> Zenodo. https://doi.org/10.5281/zenodo.⟨版本 DOI⟩

**本前端 FigTreeKit Studio v0.1.3**：

> Zeng Z., Wang Y. (2026). *FigTreeKit Studio* (Version 0.1.3) [计算机程序].
> Zenodo. https://doi.org/10.5281/zenodo.25476823

> 注：版本 DOI 精确指向 v0.1.3；concept DOI（https://doi.org/10.5281/zenodo.22766959）始终解析到
> 最新归档版本，v0.1.2 的版本 DOI 为 https://doi.org/10.5281/zenodo.22977933。

> 注：`figtreekit` 各版本的版本 DOI 请通过 concept DOI
> <https://doi.org/10.5281/zenodo.22043258>（始终指向全版本）跳转确认；
> 维护者更新引用时，版本号与版本 DOI 必须成对修改（见 [CONTRIBUTING.md](CONTRIBUTING.md#发版流程)）。

**相关链接**

- **PyPI（核心库）**：https://pypi.org/project/figtreekit/
- **源代码（核心库）**：https://github.com/ZengZichao/FigTreeKit
- **软件 DOI（核心库，concept，跨版本）**：https://doi.org/10.5281/zenodo.22043258
- **本前端 Zenodo**：v0.1.3 版本 DOI https://doi.org/10.5281/zenodo.25476823 ；concept（跨版本，始终最新）https://doi.org/10.5281/zenodo.22766959 ；v0.1.2 版本 DOI https://doi.org/10.5281/zenodo.22977933
- **描述性文章预印本**（不作为软件引用）：https://doi.org/10.64898/2026.08.27.747475

**BibTeX**：

```bibtex
@software{figtreekit2026,
  author = {Zeng, Zichao and Wang, Yinzhao},
  title = {FigTreeKit: A Python toolkit for programmatic FigTree styling, taxonomy-aware clade auditing, and phylogenetic tree rendering},
  year = {2026},
  version = {1.1.4},
  publisher = {Zenodo},
  url = {https://github.com/ZengZichao/FigTreeKit},
  doi = {10.5281/zenodo.22043258},
  note = {Concept DOI covering all versions; to cite the exact release you used, update version and the version-specific DOI together}
}

@software{figtreekitstudio2026,
  author = {Zeng, Zichao and Wang, Yinzhao},
  title = {FigTreeKit Studio},
  year = {2026},
  version = {0.1.3},
  publisher = {Zenodo},
  url = {https://github.com/ZengZichao/FigTreeKit-Studio},
  doi = {10.5281/zenodo.25476823},
  note = {Version-specific DOI for 0.1.3; concept DOI covering all versions: 10.5281/zenodo.22766959}
}
```