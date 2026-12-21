# 提交 PR 前请确认

完整的贡献流程、代码约束、文档维护与发版规则见 [CONTRIBUTING.md](../CONTRIBUTING.md)。

## 必须本地跑通

```bash
pip install -e ".[dev]"
ruff check .                          # 门禁：语法错误与未定义名
python -m pytest tests/ -v            # 全部用例通过，且**没有** skip
```

`make check` 可一次跑完以上两步；`make test-strict` 与 CI 的严格模式一致。

CI 开启了 strict 模式，出现任何 skip 都会让整次运行判失败，这是有意为之：
静默跳过等于什么都没验。涉及打包配置或冻结路径的改动，CI 会在 macOS（Apple Silicon
与 Intel）、Windows、Linux 上分别构建冻结包并运行 `--smoke-test`；本地有对应环境时
也可补跑 `make smoke`。

## 硬性约束

- [ ] 不修改 `params.to_cli_args` 的单一事实来源设计。它是 exporter 与
      generator 的共享映射，改动会同时影响界面与导出的命令行等价性。
- [ ] 渲染与样式逻辑**不得**下沉回本前端。Studio 是薄前端，渲染能力一律
      复用 `figtreekit` 核心；新增样式能力应先在核心库实现。
- [ ] 导出记录里的命令行必须能被当前平台的 shell（POSIX shell / PowerShell）
      逐字复现出与界面一致的像素。`tests/test_exporter.py::TestReplayEquivalence`
      与 `TestShellSpecificSyntax` 会断言这一点。
- [ ] 涉及网络监听、命令拼接、文件路径、请求体大小的改动，必须在
      `tests/test_hardening.py` 补对应回归测试。
- [ ] Python 文件沿用 `from __future__ import annotations`；
      JS 保持 vanilla，无构建步骤。
- [ ] 用户可见行为、依赖或平台状态有变化时，同步更新文档：
      `README.md` 与 `README_EN.md`（保持结构一致）、`CHANGELOG.md` 的 `[Unreleased]` 段，
      必要时更新 `docs/ARCHITECTURE.md` / `docs/PLATFORMS.md` / `SECURITY.md`。
- [ ] 文档相对链接与锚点可解析：`python -m pytest tests/test_docs_consistency.py -v`。

## 提交信息

沿用仓库既有的 Conventional Commits 风格，例如：

```
fix(renderer): 超时后正确终止子进程
feat(params): 新增 arc 布局透传
docs(readme): 统一中英文 README 章节结构
ci: 补 3.11 测试矩阵
```

## 版本号

版本号**分散硬编码在 8 个文件**（完整清单见
[CONTRIBUTING.md](../CONTRIBUTING.md#发版流程)）。日常修 bug 或加功能**不需要**改版本号；
发布时由维护者统一处理，`tests/test_version_consistency.py` 会守卫一致性。

## 许可证

贡献即表示同意你的代码以 GPL-2.0-or-later 授权。若改动引入或修改了
第三方组件，请同步更新 [NOTICE](../NOTICE)。