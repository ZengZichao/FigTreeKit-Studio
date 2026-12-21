# 贡献指南（Contributing to FigTreeKit Studio）

感谢你考虑为 FigTreeKit Studio 做出贡献。本文档说明开发环境、提交前门禁、
代码约束、提交规范、文档维护规则与发版流程；动手前请先通读一遍。

相关文档：[README.md](README.md)（项目入口）· [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)（架构）·
[docs/PLATFORMS.md](docs/PLATFORMS.md)（平台支持）· [SECURITY.md](SECURITY.md)（安全）·
[NOTICE](NOTICE)（授权与第三方组件）。

---

## 开发环境

- Python 3.11+（Linux CI 覆盖 3.11 与 3.12；Windows / macOS CI 使用 3.12）
- Java 8+（渲染依赖；需 `java` 在 `PATH` 中，CI 使用 Temurin 17）
- Git

```bash
git clone https://github.com/ZengZichao/FigTreeKit-Studio.git
cd FigTreeKit-Studio
pip install -e ".[dev]"     # 安装项目 + pytest / pytest-cov / ruff
```

---

## 本地门禁

提交前必须本地跑通以下检查，且**没有任何被跳过的用例**：

```bash
make lint            # ruff：只拦语法错误与未定义名（规则集见 pyproject.toml）
make test            # 全量 pytest（本地模式，允许 skip）
make test-strict     # 与 CI 一致的严格模式：出现任何 skip 即判失败
make check           # lint + 全部测试，一次跑完
make coverage        # 覆盖率报告（门槛数值只在 pyproject.toml 中定义，勿在别处抄写）
```

CI 设置 `FIGTREEKIT_STUDIO_STRICT_TESTS=1`：前置条件不满足时判**失败**而不是跳过。
静默跳过等于什么都没验却显示通过，这是有意为之。

---

## 代码约束

以下约束是项目的设计不变量，PR 评审会逐条检查：

- **不修改 `params.to_cli_args` 的单一事实来源设计。** 它是 exporter 与 generator
  的共享映射，改动会同时影响界面预览与导出命令行的等价性。
- **薄前端：渲染与样式逻辑不得下沉回本前端。** Studio 只做界面与编排，渲染能力
  一律复用 `figtreekit` 核心；新增样式能力应先在核心库实现。
- **导出即复现。** 导出记录里的命令行必须能被 shell 逐字复现出与界面一致的像素，
  `tests/test_exporter.py::TestReplayEquivalence` 会断言这一点。
- **安全改动必须带回归测试。** 涉及网络监听、命令拼接、文件路径、请求体大小的
  改动，请在 `tests/test_hardening.py` 补充对应断言。
- **冻结包路径必须保持可用。** `sys.frozen` 分支（进程内执行 figtreekit CLI）与
  打包配置的改动须有测试覆盖；CI 会在 macOS（Apple Silicon 与 Intel）、Windows、Linux
  上分别构建冻结包并运行 `--smoke-test`，本地有对应环境时也可跑 `make smoke`。
- **代码风格**：Python 文件沿用 `from __future__ import annotations`；JS 保持
  vanilla，不引入构建步骤；注释解释「为什么」而非复述代码。

---

## 提交规范

提交信息沿用仓库既有的 [Conventional Commits](https://www.conventionalcommits.org/) 风格：

```
fix(renderer): 超时后正确终止子进程
feat(params): 新增 arc 布局透传
docs(readme): 统一中英文 README 章节结构
ci: 补 3.11 测试矩阵
```

- 标题使用祈使语气、说明改了什么；正文解释**为什么**改以及权衡。
- 一个 PR 聚焦一件事；行为变更请同时更新测试与文档（见下节）。
- 提交 PR 时请按 `.github/pull_request_template.md` 的清单自查。

---

## 测试要求

| 测试文件 | 覆盖内容 |
|---|---|
| `tests/test_params.py` | 参数 schema 与 `to_cli_args` / `to_config_dict` 映射 |
| `tests/test_exporter.py` | 导出命令与生成器一致性、POSIX / PowerShell 语法、回放等价（`TestReplayEquivalence`） |
| `tests/test_generator.py` / `test_generator_frozen.py` | 生成链路、冻结包进程内执行与超时/锁行为 |
| `tests/test_renderer.py` | JAR 定位、Java 版本检查、渲染错误处理 |
| `tests/test_cli.py` / `test_desktop.py` | 控制台入口分支、桌面窗口与浏览器回退 |
| `tests/test_e2e_smoke.py` | 端到端：启动服务 → 生成 `.nex` → 渲染并返回图像 |
| `tests/test_hardening.py` | 路径穿越、绑定地址、请求体上限、JAR 一致性 |
| `tests/test_i18n_static.py` | 页面 `data-i18n` 与词典完整性、Logo 静态检查 |
| `tests/test_version_consistency.py` | 版本号跨文件一致、LICENSE 可被 GitHub 识别 |
| `tests/test_docs_consistency.py` | 文档相对链接、锚点与中英文 README 结构一致性 |

要求：新增行为配新测试；修复缺陷配回归测试；不要用 `pytest.skip` 掩盖环境缺失
（需要真实 JAR / Java 的用例请使用既有的 `requires_jar` / `requires_java` marker）。

---

## 文档规范

文档体系与各文件职责：

| 文档 | 职责 | 何时必须同步更新 |
|---|---|---|
| [README.md](README.md) / [README_EN.md](README_EN.md) | 项目入口：特性、安装、快速开始、文档导航 | 用户可见行为、依赖、启动方式、平台状态变化时（中英文须同步） |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | 架构、模块职责、请求链路、设计不变量 | 模块拆分、接口契约、不变量变化时 |
| [docs/PLATFORMS.md](docs/PLATFORMS.md) | 平台支持矩阵、桌面后端差异、已知限制 | 平台验证状态、依赖或打包方式变化时 |
| [CHANGELOG.md](CHANGELOG.md) | 变更记录（Keep a Changelog） | 每个用户可见改动记入顶部 `## [Unreleased]` |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 本文件：贡献流程与维护规则 | 门禁、流程、规范变化时 |
| [SECURITY.md](SECURITY.md) | 漏洞报告渠道与攻击面 | 报告渠道或安全边界变化时 |
| [NOTICE](NOTICE) | 授权声明与第三方组件清单 | 新增/修改第三方组件或 JAR 内容变化时 |
| [CITATION.cff](CITATION.cff) | 机器可读引用元数据 | 发版时与版本号、日期、DOI 同步 |

写作规则：

- **中英文 README 结构对齐**：二级章节数量与顺序、相对文档链接集合必须一致；
  由 `tests/test_docs_consistency.py` 守卫。
- **链接只用相对路径**指向仓库内文件（带 `#锚点` 时锚点须对应目标标题）；
  外部链接使用完整 URL。
- **CHANGELOG 格式**：遵循 Keep a Changelog；小节只用 `Added` / `Changed` /
  `Deprecated` / `Removed` / `Fixed` / `Security`，未发布改动先记入 `## [Unreleased]`，
  发版时改为 `## [x.y.z] - YYYY-MM-DD`。
- **单一事实来源**：覆盖率门槛数值只写在 `pyproject.toml`，版本号同步规则只写在
  本文件的[发版流程](#发版流程)；其他文档只做指向，不复制数值或清单。
- **不把维护者 TODO 留在用户文档里**：待办事项写进 `CHANGELOG.md` 的 `[Unreleased]`
  或 issue，不在 README 正文保留「待处理」注记。
- 文档修改后运行 `python -m pytest tests/test_docs_consistency.py tests/test_version_consistency.py -v`。

---

## 构建与打包

三平台的受支持打包路径都是 PyInstaller，共用同一份 `FigTreeKit Studio.spec`（按构建平台自动切换配置）：

```bash
make build     # pip install "pyinstaller>=6.0" + PyInstaller 构建当前平台产物
make smoke     # 在冻结包内运行 --smoke-test（完整生成链：服务 → 生成 → Java 渲染）
```

- 产物按平台生成：
  - macOS：`dist/FigTreeKit Studio.app`（Apple Silicon 为 arm64，Intel 为 x86_64；含 icon.icns、static、JAR）；
  - Windows：`dist\FigTreeKit Studio\FigTreeKit Studio.exe`（onedir，含 icon.ico）；
  - Linux：`dist/FigTreeKit Studio/FigTreeKit Studio`（onedir）。
- 打包产物自检必须通过：
  - macOS：`"./dist/FigTreeKit Studio.app/Contents/MacOS/FigTreeKit Studio" --smoke-test`
  - Windows（PowerShell）：`Start-Process -FilePath ".\dist\FigTreeKit Studio\FigTreeKit Studio.exe" -ArgumentList '--smoke-test' -Wait -PassThru`
  - Linux：`"./dist/FigTreeKit Studio/FigTreeKit Studio" --smoke-test`
- CI 在 macOS（`macos-26` 与 `macos-15-intel`）、Windows、Linux 上都会执行构建与冻结包自检。
- `setup_py2app.py` 是 2020 年后不再维护的 py2app 路径，**已废弃**，仅作存档保留，请勿使用。
- 平台覆盖现状与跨平台限制见 [docs/PLATFORMS.md](docs/PLATFORMS.md)。

---

## 发版流程

版本号目前**分散硬编码在 8 个文件**，发布时必须成组更新，否则
`tests/test_version_consistency.py` 与 Release 工作流会让发布失败：

1. `pyproject.toml` — `[project].version`
2. `figtreekit_studio/__init__.py` — `__version__`（其余各处的参照值）
3. `CITATION.cff` — `version` 与 `date-released`（日期须与 CHANGELOG 条目同日）
4. `CHANGELOG.md` — 把 `## [Unreleased]` 改为 `## [x.y.z] - YYYY-MM-DD`
5. `README.md` — `**vX.Y.Z — 当前发布版本**` 行与引用章节
6. `README_EN.md` — `**vX.Y.Z — current release**` 行与引用章节
7. `FigTreeKit Studio.spec` — `CFBundleShortVersionString` / `CFBundleVersion`
8. `setup_py2app.py` — `CFBundleShortVersionString` / `CFBundleVersion`（存档文件，仍受测试约束）

发版步骤：

1. 按上表同步版本号、CHANGELOG 日期与 CITATION 的 `date-released`；
2. `CITATION.cff` 与两个 README 的引用章节必须指向可解析的 DOI：可先用 concept DOI
   （始终解析到最新归档版本）；若填入版本 DOI，则**版本号与版本 DOI 必须成对更新**，只改其一
   即产生错误引用；Zenodo 归档新版本并生成版本 DOI 后，把新版本 DOI 补记到 `CITATION.cff`
   的 `identifiers` 与两个 README 的引用章节；
3. 本地跑 `make check` 与 `python -m pytest tests/test_version_consistency.py -v`；
4. 打 tag 并推送：`git tag vX.Y.Z && git push origin vX.Y.Z`，由
   `.github/workflows/release.yml` 校验版本一致性并创建 GitHub Release。

---

## 许可证与第三方组件

贡献即表示同意你的代码以 **GPL-2.0-or-later** 授权（详见 [LICENSE](LICENSE) 与
[NOTICE](NOTICE) 顶部的授权声明）。若改动引入或修改了第三方组件，请同步更新
[NOTICE](NOTICE) 的组件清单；任何涉及 `figtree_patched.jar` 的改动还必须同步核对
其中的 SHA-256 与体积，并保持与核心库 `figtreekit` 随包 JAR 字节一致。

第三方许可证核查结论（FigTree 为 GPL-2.0-or-later；iText 的 AGPL-3.0 经 GPL-3.0
兼容路径组合分发；补丁源码与重建流程见核心仓库）记录在 [NOTICE](NOTICE) 第 1–2 节。