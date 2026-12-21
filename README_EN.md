# FigTreeKit Studio

[![CI](https://github.com/ZengZichao/FigTreeKit-Studio/actions/workflows/ci.yml/badge.svg)](https://github.com/ZengZichao/FigTreeKit-Studio/actions/workflows/ci.yml)
[![License: GPL-2.0-or-later](https://img.shields.io/badge/License-GPL--2.0--or--later-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![Stage: Alpha](https://img.shields.io/badge/stage-alpha-orange.svg)](CHANGELOG.md)
[![ORCID](https://img.shields.io/badge/ORCID-0000--0001--6553--970X-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0000-0001-6553-970X)

> Desktop app · Visual parameter tuning · Live preview · Reproducible script export

FigTreeKit Studio is the visual front-end for [`figtreekit`](https://pypi.org/project/figtreekit/). It provides a graphical interface for parameter tuning, live PNG preview, equivalent CLI commands, and JSON configuration export, enabling non-programming biologists and reviewers to quickly style phylogenetic trees while preserving full reproducibility.

[🇨🇳 中文](README.md) · 🇬🇧 English

**v0.1.2 — current release**

- 🖥️ **Standalone desktop app**: runs in a native window (pywebview), no browser required; falls back to browser mode automatically when no desktop window is available
- 🌐 **Bilingual UI (Chinese / English)**: one-click switch (top-right `EN / 中文`), auto-remembered, defaults to system language on first launch
- 🌿 **SVG vector logo**: minimalist black/white/grey phylogenetic tree (`static/logo.svg`), also used as the app icon
- ♿ **Accessibility**: WCAG AA contrast, `aria-live` status announcements, keyboard focus management
- 🔒 **Security hardening**: path-traversal protection, CSP security headers, request body size limit

**Design principles**: thin front-end (zero business logic in the front-end) + unchanged core (reuses figtreekit directly) + reproducibility first (what you see in the GUI = what you get from the command line).

## Contents

- [Features](#features)
- [Platform support](#platform-support)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Export = reproduce](#export--reproduce)
- [Architecture](#architecture)
- [Project structure](#project-structure)
- [Development and testing](#development-and-testing)
- [Documentation index](#documentation-index)
- [License](#license)
- [Security](#security)
- [Contributing](#contributing)
- [Citation](#citation)

---

## Features

### Current release (v0.1.2)
- ✅ Desktop app: native window (pywebview), with automatic fallback to browser mode when unavailable
- ✅ Bilingual UI, one-click switch with memory
- ✅ SVG vector logo (minimalist black/white/grey) + matching app icon
- ✅ Tree input: paste Newick/Nexus text or upload a file
- ✅ Layout: rectilinear / polar / radial
- ✅ Tip label show/hide + radial alignment
- ✅ Appearance: background color, foreground color, branch line width, font/family/size/style/label color
- ✅ Automatic coloring by taxonomic rank (`--auto-color`)
- ✅ Collapsing by taxonomic rank (`--collapse-rank` + cartoon/collapse styles)
- ✅ Scale axis + scale bar
- ✅ Node/branch label show/hide and properties
- ✅ Polar parameters (angle range / root angle)
- ✅ Rectangular tree curvature
- ✅ Legend show/hide and position
- ✅ Live PNG/SVG/PDF/JPEG preview
- ✅ Export equivalent CLI command + JSON config
- ✅ Console entry `figtreekit-studio`

### Planned

**P1**
- Clade-level manual highlight/coloring
- Taxonomy mapping file upload to drive coloring/collapsing (UI marked "planned" and disabled)
- Preset themes

**P2**
- Batch mode
- History/sessions
- Input validation feedback

---

## Platform support

| Platform | Status | Notes |
|----------|--------|-------|
| macOS (Apple Silicon) | ✅ Supported | CI builds the `.app` and runs `--smoke-test` inside the frozen bundle; a double-clickable app bundle is provided |
| macOS (Intel) | ⚠️ Unverified | Current bundle is arm64 only; source install may work |
| Linux | ⚠️ Source runnable, support not claimed | Static checks and unit/integration tests run on Ubuntu in CI; the native window needs an extra pywebview GTK or Qt backend, otherwise it falls back to browser mode automatically |
| Windows | ❌ Unverified | No CI coverage and no packaging configuration; untested |

- macOS is the primary verified environment; **no cross-platform support is claimed for Windows or Linux**.
- Rendering on every platform requires **Java 8+** available as `java` on `PATH`.
- Per-platform dependency differences, desktop backends, and known limitations are documented in [docs/PLATFORMS.md](docs/PLATFORMS.md).

---

## Installation

FigTreeKit Studio is **not published on PyPI**. Install it from this
repository (the distribution name is `figtreekit-studio`, and it pulls in the
`figtreekit` core automatically):

```bash
git clone https://github.com/ZengZichao/FigTreeKit-Studio.git
cd FigTreeKit-Studio
pip install .
```

The source archive is also downloadable at
<https://github.com/ZengZichao/FigTreeKit-Studio/archive/refs/tags/v0.1.2.tar.gz>. This front end is
archived on Zenodo: version DOI <https://doi.org/10.5281/zenodo.22977933> (v0.1.2), concept DOI
<https://doi.org/10.5281/zenodo.22766959> (all versions). The core `figtreekit` package is archived
separately.

**Runtime dependencies**:
- Python 3.11+
- Java 8 or later (JRE/JDK, for rendering; the version is reported by `java -version` and checked at startup)
- `figtreekit[render]` 1.1.3+ (installed automatically; the `[render]` extra pulls in Pillow for the
  post-render appearance pass)
- `pywebview` 5.0+ (installed automatically, provides the native desktop window)

> ⚠️ This project is in the Alpha stage; APIs and UI may change across versions.

---

## Quick start

### Launch

```bash
figtreekit-studio                    # native desktop window (default, no browser)
figtreekit-studio --browser          # open in the system browser instead
figtreekit-studio --no-window        # start the server only, no UI
figtreekit-studio --port 9000 --browser
python -m figtreekit_studio          # equivalent entry point
```

The macOS app bundle (`FigTreeKit Studio.app`) is double-click to launch — also a native window, no browser or command line required.

### First render

1. Paste Newick/Nexus tree text on the left form (or upload a `.tre/.nwk/.nex` file).
2. Adjust layout, appearance, taxonomy, scale axis, and other parameters.
3. Click "⚡ Generate preview + export script".
4. The rendered preview appears on the right in real time.
5. The equivalent CLI command and JSON config are shown at the bottom-right, one-click copy.

> On first use, if Java is unavailable or the JAR is missing, the UI gives clear guidance (in the interface language). Click the "环境检测" (Environment check) button at the top-right to verify.

### Language switching

The **`EN` / `中文`** button at the top-right switches all UI text (form labels, buttons, hints, error messages) at any time. The choice is written to `localStorage` and persists on next launch; the first launch auto-selects based on the system language.

---

## Export = reproduce

The CLI commands exported by Studio are exactly what the generator actually executes (sharing a single source of truth, `params.to_cli_args`):

```bash
python -m figtreekit input.tre -o output.nex --force \
  --layout polar --tip-labels-hide --set polarLayout.alignTipLabels=false --background-color '#FAFAFA' --branch-width 2.0 --auto-color phylum --scale-axis-show \
  --render output.png --render-format PNG --render-width 1600 --render-height 1000
```

Corresponding JSON config (directly consumable by `figtreekit --config`):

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

> **JSON config capability boundary**: automatic coloring (`--auto-color`) and taxonomic collapsing (`--collapse-rank` / `--collapse-style`) are figtreekit clade operations — independent switches in the CLI, with no corresponding simple keys in the config schema. Therefore **the JSON config does not include these three items**; only the CLI command can fully reproduce results that include coloring/collapsing. For full reproducibility, always rely on the exported CLI command.

> **Shell syntax note**: exported commands are written for a POSIX shell (bash/zsh), using `\` line continuations and single quotes around arguments such as `#RRGGBB`. They cannot be pasted verbatim into Windows PowerShell or cmd; use the `--config` JSON instead, or adapt the quoting and line continuations to your shell.

---

## Architecture

```
Desktop window (pywebview native window, optional --browser fallback)
    │ HTTP (JSON, localhost loopback only)
    ▼
FigTreeKit Studio backend (Python)
  ┌──────────┐  ┌───────────┐  ┌──────────┐
  │ params   │  │ generator │  │ renderer │
  │ (schema) │  │ (→.nex)   │  │ (→png)   │
  └──────────┘  └───────────┘  └──────────┘
                     │               │
                     ▼               ▼
               figtreekit      figtree_patched.jar
               (CLI/API)       (java -jar)
```

All generation/rendering logic reuses figtreekit; Studio itself contains no business logic. When frozen into a bundle (.app), the generator automatically switches to running figtreekit CLI in-process. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the request flow, module responsibilities, and design invariants.

---

## Project structure

```
FigTreeKit-Studio/
├── README.md / README_EN.md   # entry documentation (Chinese / English)
├── CONTRIBUTING.md            # contributing guide, gates, and release process
├── CHANGELOG.md               # change log (Keep a Changelog)
├── SECURITY.md                # security policy and vulnerability reporting
├── NOTICE                     # license notices and third-party inventory
├── CITATION.cff               # machine-readable citation metadata
├── docs/
│   ├── ARCHITECTURE.md        # architecture, modules, and invariants
│   └── PLATFORMS.md           # platform support matrix and limitations
├── figtreekit_studio/
│   ├── __init__.py
│   ├── __main__.py            # python -m figtreekit_studio
│   ├── cli.py                 # console entry (desktop window / --browser / --no-window)
│   ├── desktop.py             # pywebview native desktop window
│   ├── server.py              # HTTP server (127.0.0.1 only)
│   ├── core/
│   │   ├── params.py          # parameter schema + UI↔figtreekit mapping
│   │   ├── generator.py       # parameters → figtreekit → .nex (in-process when frozen)
│   │   ├── renderer.py        # .nex → png/pdf/svg/jpeg
│   │   └── exporter.py        # parameters → CLI command + JSON config
│   ├── static/                # index.html / app.js / style.css / logo.svg
│   └── data/
│       └── figtree_patched.jar # bundled fallback copy
├── tests/                     # unit / static / E2E / documentation-consistency tests
├── assets/
│   └── icon.icns              # macOS app icon generated from logo.svg
├── FigTreeKit Studio.spec     # PyInstaller configuration (macOS .app)
├── setup_py2app.py            # deprecated py2app alternative (archive only)
├── Makefile
├── pyproject.toml
└── .github/                   # CI / Release workflows and Issue / PR templates
```

---

## Development and testing

```bash
pip install -e ".[dev]"
make check          # static checks + full test suite
make test-strict    # run in CI's strict mode: any skipped test fails the run
```

`make test-strict` matches CI: **any skip fails the run**. This is deliberate —
a silent skip means nothing was verified while the build still looks green.

| Layer | Content |
|------|------|
| Unit | `params.to_cli_args` / `to_config_dict` mapping correct |
| Unit | exporter and generator share the same mapping (no drift) |
| Unit | renderer JAR missing/timeout error handling |
| Unit | the two shipped `figtree_patched.jar` copies are byte-identical (drift guard) |
| Unit | frozen in-process execution, CLI entry, and desktop fallback logic |
| Static | logo.svg / i18n dictionary / page data-i18n completeness |
| Static | documentation relative links resolve; Chinese/English READMEs stay in sync |
| Static | version numbers stay consistent across 8 files (see `tests/test_version_consistency.py`) |
| E2E | start server → POST Newick → return valid PNG base64 |
| E2E | frozen bundle `--smoke-test` runs the full generation chain (in CI) |

CI covers Python 3.11 and 3.12 (matching `requires-python = ">=3.11"`).
Static checks and the unit/integration tests run on Ubuntu — the code under test
has no macOS-specific branches, and Linux runners are free for public repos
while macOS runners are billed at 10x. Only the PyInstaller bundle and its
frozen-bundle self-check run on macOS.

Building the macOS `.app`: `make smoke` (runs `make build` first, then `--smoke-test` inside the frozen bundle; see [CONTRIBUTING.md](CONTRIBUTING.md)).
The py2app path in `setup_py2app.py` is deprecated and kept for archive purposes only.

---

## Documentation index

| Document | Content |
|----------|---------|
| [README.md](README.md) / [README_EN.md](README_EN.md) | Entry point: features, installation, quick start, documentation map |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Development setup, local gates, code constraints, commit conventions, release and docs rules |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Architecture overview, request flow, module responsibilities, invariants, frozen bundle mechanics |
| [docs/PLATFORMS.md](docs/PLATFORMS.md) | Platform support matrix, desktop window backends, known limitations |
| [CHANGELOG.md](CHANGELOG.md) | Release history (Keep a Changelog format) |
| [SECURITY.md](SECURITY.md) | Vulnerability reporting channels, supported versions, attack surface |
| [NOTICE](NOTICE) | License notices, third-party inventory, unresolved AGPL conflict |
| [CITATION.cff](CITATION.cff) | Machine-readable citation metadata |

---

## License

This project is licensed under **GPL-2.0-or-later**. See [LICENSE](LICENSE) and the license statement at the top of [NOTICE](NOTICE).

### ⚠️ Unresolved third-party license conflict

The bundled `figtree_patched.jar` contains **iText under AGPL-3.0**.
AGPL-3.0 and GPL-2.0 are not compatible, and **this has not been resolved**.
As recorded in [NOTICE](NOTICE), the license files shipped inside the JAR for FigTree
are **Apache-2.0**, which disagrees with the upstream FigTree license statement;
the upstream license still needs verification.

See [NOTICE](NOTICE) for the full third-party inventory, the JAR's SHA-256
fingerprint, and the possible directions for resolving the conflict.
Do not distribute artifacts from this repository until that review is done.

---

## Security

Please do not open a public issue for security problems. See [SECURITY.md](SECURITY.md).

---

## Contributing

Issues and Pull Requests are welcome. Before starting, read [CONTRIBUTING.md](CONTRIBUTING.md) —
it covers the development environment, pre-submit gates, code constraints, commit message conventions,
and documentation maintenance rules. Key requirements:

- Run `make check` before submitting and make sure everything passes
- Follow the existing code style (Python: `from __future__ import annotations`; JS: vanilla, no build step)
- Do not modify the single source of truth design of `params.to_cli_args`
- Update [NOTICE](NOTICE) if you add or modify a third-party component

---

## Citation

FigTreeKit Studio is built on top of [`figtreekit`](https://pypi.org/project/figtreekit/). If you use FigTreeKit (or its visual front-end FigTreeKit Studio) in your research, please cite **the software and version you actually used**:

**Core library `figtreekit`** (replace version and version DOI together with the release you actually used):

> Zeng Z., Wang Y. (2026). *FigTreeKit: A Python toolkit for programmatic FigTree styling,
> taxonomy-aware clade auditing, and phylogenetic tree rendering* (Version ⟨version⟩) [Computer software].
> Zenodo. https://doi.org/10.5281/zenodo.⟨version DOI⟩

**This front end, FigTreeKit Studio v0.1.2**:

> Zeng Z., Wang Y. (2026). *FigTreeKit Studio* (Version 0.1.2) [Computer software].
> Zenodo. https://doi.org/10.5281/zenodo.22977933

> Note: look up the version-specific Zenodo DOI of a `figtreekit` release via the concept DOI
> <https://doi.org/10.5281/zenodo.22043258> (always resolves to all versions). When maintainers update
> the citation, the version number and the version DOI must be changed as a pair (see [CONTRIBUTING.md](CONTRIBUTING.md)).

**Related links**

- **PyPI (core)**: https://pypi.org/project/figtreekit/
- **Source code (core)**: https://github.com/ZengZichao/FigTreeKit
- **Software DOI (core, concept, all versions)**: https://doi.org/10.5281/zenodo.22043258
- **This front end on Zenodo**: v0.1.2 https://doi.org/10.5281/zenodo.22977933 ; concept (all versions) https://doi.org/10.5281/zenodo.22766959
- **Preprint of the article describing it** (not the software citation): https://doi.org/10.64898/2026.08.27.747475

**BibTeX**:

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
  version = {0.1.2},
  publisher = {Zenodo},
  url = {https://github.com/ZengZichao/FigTreeKit-Studio},
  doi = {10.5281/zenodo.22977933}
}
```