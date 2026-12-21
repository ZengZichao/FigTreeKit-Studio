"""文档体系一致性守卫。

文档漂移（README 谎报 CI 实况、相对链接失效、中英文 README 结构分叉）
不会让任何代码报错，却会长期误导使用者。本测试把文档承诺变成可执行断言：

  * 文档中的相对链接必须指向真实存在的文件，带锚点的链接必须能在目标文件中
    找到对应标题（按 GitHub 的标题 slug 规则）；
  * 必读文档集合必须存在，且在中英文 README 的文档索引中都被引用；
  * 中英文 README 的二级章节数量一致、相对文档链接集合一致；
  * CHANGELOG 遵循 Keep a Changelog 的标准小节类型。
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

#: 参与链接校验的 Markdown 文档
DOC_FILES = [
    "README.md",
    "README_EN.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "docs/ARCHITECTURE.md",
    "docs/PLATFORMS.md",
    ".github/pull_request_template.md",
    ".github/ISSUE_TEMPLATE/bug_report.md",
    ".github/ISSUE_TEMPLATE/feature_request.md",
]

#: 文档体系的必备文件（存在 + 被两个 README 的文档索引引用）
REQUIRED_DOCS = [
    "README.md",
    "README_EN.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "SECURITY.md",
    "NOTICE",
    "CITATION.cff",
    "docs/ARCHITECTURE.md",
    "docs/PLATFORMS.md",
]

LINK_RE = re.compile(r"!?\[[^\]\n]*\]\(([^)\n]+)\)")
H2_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
H3_RE = re.compile(r"^###\s+(.+?)\s*$", re.MULTILINE)
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.MULTILINE)

ALLOWED_CHANGELOG_TYPES = {
    "Added", "Changed", "Deprecated", "Removed", "Fixed", "Security",
}


def _read(rel_path: str) -> str:
    path = ROOT / rel_path
    assert path.is_file(), f"文档缺失：{rel_path}"
    return path.read_text(encoding="utf-8")


def _strip_code_blocks(text: str) -> str:
    """去掉围栏代码块与行内代码，避免把示例代码里的方括号当成链接。"""
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return re.sub(r"`[^`\n]*`", "", "\n".join(out))


def _links(text: str) -> list[str]:
    """提取 Markdown 链接目标（已去掉标题与尖括号）。"""
    targets: list[str] = []
    for m in LINK_RE.finditer(_strip_code_blocks(text)):
        raw = m.group(1).strip()
        # [text](target "title") / [text](<target>)
        target = raw.split()[0].strip("<>")
        targets.append(target)
    return targets


def _slug(heading: str) -> str:
    """按 GitHub 规则把标题转成锚点：小写、去标点、空格转连字符。

    例："Export = reproduce" -> "export--reproduce"；"构建与打包" -> "构建与打包"。
    """
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = text.replace("`", "").replace("**", "").replace("__", "")
    chars = [ch for ch in text.strip().lower() if ch.isalnum() or ch in " -"]
    return "".join(chars).replace(" ", "-")


def _anchors(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for m in HEADING_RE.finditer(_strip_code_blocks(path.read_text(encoding="utf-8"))):
        base = _slug(m.group(1))
        n = counts.get(base, 0)
        counts[base] = n + 1
        slugs.add(base if n == 0 else f"{base}-{n}")
    return slugs


def _relative_links(rel_path: str) -> list[str]:
    targets = []
    for target in _links(_read(rel_path)):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        targets.append(target)
    return targets


class TestDocumentsExist:
    @pytest.mark.parametrize("rel_path", REQUIRED_DOCS)
    def test_required_document_exists(self, rel_path):
        assert (ROOT / rel_path).is_file(), f"文档体系缺少必备文件：{rel_path}"


class TestLinksAndAnchors:
    @pytest.mark.parametrize("rel_path", DOC_FILES)
    def test_all_relative_links_resolve(self, rel_path):
        doc = ROOT / rel_path
        problems: list[str] = []
        for target in _links(_read(rel_path)):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if target.startswith("#"):
                # 文内锚点
                anchor = target[1:]
                if anchor not in _anchors(doc):
                    problems.append(f"{target}（本文档无此标题锚点）")
                continue
            file_part, _, anchor = target.partition("#")
            resolved = (doc.parent / file_part).resolve()
            if not resolved.is_file():
                problems.append(f"{target}（目标文件不存在）")
                continue
            if anchor and anchor not in _anchors(resolved):
                problems.append(f"{target}（目标文件无标题锚点 {anchor!r}）")
        assert not problems, f"{rel_path} 中存在无法解析的链接：\n" + "\n".join(problems)


class TestBilingualReadmesStayInSync:
    def test_secondary_heading_counts_match(self):
        zh = H2_RE.findall(_strip_code_blocks(_read("README.md")))
        en = H2_RE.findall(_strip_code_blocks(_read("README_EN.md")))
        assert len(zh) == len(en) >= 10, (
            f"中英文 README 的二级章节数量不一致：zh={len(zh)} en={len(en)}\n"
            f"zh: {zh}\nen: {en}"
        )

    def test_referenced_repository_documents_match(self):
        def doc_targets(rel_path: str) -> set[str]:
            return {
                t.partition("#")[0]
                for t in _relative_links(rel_path)
                if t.partition("#")[0].endswith((".md", ".cff")) or t.partition("#")[0] == "NOTICE"
            }

        zh = doc_targets("README.md")
        en = doc_targets("README_EN.md")
        assert zh == en, (
            "中英文 README 引用的文档集合不一致：\n"
            f"仅中文有：{sorted(zh - en)}\n仅英文有：{sorted(en - zh)}"
        )

    @pytest.mark.parametrize("rel_path", ["README.md", "README_EN.md"])
    def test_document_index_covers_required_docs(self, rel_path):
        linked = {t.partition("#")[0] for t in _relative_links(rel_path)}
        missing = [d for d in REQUIRED_DOCS if d not in linked]
        assert not missing, f"{rel_path} 的文档索引缺少：{missing}"


class TestChangelogFollowsKeepAChangelog:
    def test_has_released_entry_and_unreleased_section(self):
        text = _read("CHANGELOG.md")
        assert re.search(r"^## \[Unreleased\]\s*$", text, re.MULTILINE), (
            "CHANGELOG.md 顶部应有 `## [Unreleased]` 段用于累积未发布改动"
        )
        assert re.search(r"^## \[\d+\.\d+\.\d+\] - \d{4}-\d{2}-\d{2}\s*$", text, re.MULTILINE), (
            "CHANGELOG.md 缺少 `## [x.y.z] - YYYY-MM-DD` 形式的已发布条目"
        )

    def test_third_level_sections_use_standard_types(self):
        text = _strip_code_blocks(_read("CHANGELOG.md"))
        # 只取 `## [version]` 条目内的小节（跳过顶部的说明文字与底部链接定义）
        sections = H3_RE.findall(text)
        bad = [s for s in sections if s not in ALLOWED_CHANGELOG_TYPES]
        assert not bad, (
            f"CHANGELOG.md 存在非 Keep a Changelog 标准的小节类型：{bad}；"
            f"允许：{sorted(ALLOWED_CHANGELOG_TYPES)}"
        )

    def test_release_entries_have_link_references(self):
        text = _read("CHANGELOG.md")
        versions = re.findall(r"^## \[(\d+\.\d+\.\d+)\] - ", text, re.MULTILINE)
        assert versions, "CHANGELOG.md 中找不到已发布版本条目"
        for v in versions:
            assert re.search(rf"^\[{re.escape(v)}\]: https://", text, re.MULTILINE), (
                f"CHANGELOG.md 缺少版本 [{v}] 的链接引用定义"
            )