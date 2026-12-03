<div align="center">

<p align="center">🌐 <a href="README.md">简体中文</a> · <strong>English</strong></p>

<img src="docs/banner.png" alt="CNS Paper Figure Gallery Banner" width="920">

# 🎨 CNS Paper Figure Gallery
### Figure 1 & Graphical Abstract inspiration from Cell, Nature, and Science journals · All Disciplines · Monthly Updated

### 💖 Sponsorship and resource support

**Keep scientific figure inspiration open and help make curated visual design & palettes accessible across all disciplines.**

Individuals and organizations are welcome to support ongoing figure curation, automated monthly updates, and palette tools via **tips, AI model/API credits, or cloud compute**. Starring the repo, suggesting journals, and sharing with labmates are also warmly appreciated!

**♡ Support the author: [Jump to WeChat Pay QR](#-support-the-author) · Online Support Page: [support.html](https://daydayup-xq.github.io/cns-paper-figure-gallery/support.html)**

[![Website](https://img.shields.io/website?down_color=lightgrey&label=Gallery&up_color=blue&up_message=online&url=https://daydayup-xq.github.io/cns-paper-figure-gallery/)](https://daydayup-xq.github.io/cns-paper-figure-gallery/)
<!-- AUTO:BADGES:START -->
![Figures](https://img.shields.io/badge/figures-8%2C270-orange)
![Flagship·Subjournal·OA](https://img.shields.io/badge/Flagship%C2%B7Sub%C2%B7OA-4661%C2%B72957%C2%B7652-gold)
[![Curated Palettes](https://img.shields.io/badge/curated%20palettes-10-teal)](#-static-agent-api-beta)
![Journals](https://img.shields.io/badge/journals-Cell%C2%B7Nature%C2%B7Science%20(68)-purple)
![Years](https://img.shields.io/badge/years-2024--2026-success)
<!-- AUTO:BADGES:END -->
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](scripts/crawl_cns_figures.py)
[![License: MIT](https://img.shields.io/badge/code%20license-MIT-green.svg)](LICENSE)
[![Images license](https://img.shields.io/badge/images-Official%20CDN%20%2F%20OA-yellow.svg)](#-%EF%B8%8F-copyright)
![Last commit](https://img.shields.io/github/last-commit/daydayup-xq/cns-paper-figure-gallery)
![Stars](https://img.shields.io/github/stars/daydayup-xq/cns-paper-figure-gallery?style=social)

<p align="center">🌐 <a href="README.md">简体中文</a> · <strong>English</strong></p>

Before drawing your paper's Figure 1, see how Cell, Nature, and Science compose and color theirs.  
A searchable, multi-dimensional Figure 1 & Graphical Abstract gallery with extracted 5-color palettes. Pure static, zero build, works offline.

[🌐 Live Gallery](https://daydayup-xq.github.io/cns-paper-figure-gallery/) ·
[🎨 Color Palettes](#-scientific-color-palettes) ·
[🤖 Static Agent API](#-static-agent-api-beta) ·
[📊 Dataset Scale](#-dataset-scale) ·
[🧭 Visual Patterns](#-visual-patterns) ·
[🚀 Quick Start](#-quick-start) ·
[♡ Support the Author](#-support-the-author)

</div>

## 🤝 Sponsor Partners

Thanks to our sponsor partner supporting scientific writing and figure creation workflows alongside this open gallery. Click the banner or links below to explore.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://xqai.top"><strong>XQAI · Self-Service AI Membership Center</strong></a><br>
      <a href="https://xqai.top"><img src="docs/xqai-banner.svg" alt="XQAI Self-Service ChatGPT Plus and Pro Recharge" width="430"></a><br>
      <sub>24/7 ChatGPT Plus &amp; Pro Recharge · No Password Sharing｜<a href="https://xqai.top"><strong>Visit xqai.top ↗</strong></a></sub>
      <details>
        <summary><sub>Details &amp; Research Workflow Notes</sub></summary>
        <p>Thanks to <strong>XQAI (https://xqai.top)</strong> for sponsoring this project!</p>
        <ul>
          <li><strong>Self-Service &amp; Account Safe</strong>: Activate or renew ChatGPT Plus / Pro via official self-service codes — <b>never hand over your login password</b> to third parties.</li>
          <li><strong>Available 24/7</strong>: Instant automated processing ideal for manuscript deadlines, literature synthesis, and grant preparation.</li>
          <li><strong>Research Figure Workflow Companion</strong>: Pick a target <code>Figure 1</code> layout and copy an extracted <code>Python / R</code> HEX palette from this gallery, then pair it with ChatGPT Plus / Pro to generate reusable <code>matplotlib</code>, <code>ggplot2</code>, or TikZ plotting scripts and refine figure captions.</li>
        </ul>
        <a href="https://xqai.top">Visit XQAI Recharge Center ↗</a>
      </details>
    </td>
    <td width="50%" valign="top">
      <a href="#-support-the-author"><strong>💖 Sponsor Slot Available</strong></a><br><br>
      <sub>Individuals, AI tooling teams, and academic partners are welcome to sponsor compute, API credits, or maintenance so CNS Figure Gallery remains free and continuously updated.</sub><br><br>
      <sub>👉 <a href="#-support-the-author">Buy the author a coffee ☕</a> · <a href="https://daydayup-xq.github.io/cns-paper-figure-gallery/support.html">Support Page ↗</a></sub>
    </td>
  </tr>
</table>

<sub>Partner descriptions are provided for reference; service terms, pricing, and availability follow the partner's official website.</sub>

---

**CNS Paper Figure Gallery** continuously curates main figures (`Figure 1` and `Graphical Abstract`) from recent articles published in the three flagships — **Cell, Nature, and Science** — plus **65 specialty & OA sub-journals** (live counts and per-journal breakdown are shown in the badges above and [📊 Dataset Scale](#-dataset-scale)). It is designed as a visual layout and color-palette reference for researchers, not a paper ranking. Every card links to the original DOI / PMC article and includes publisher family, journal tier, discipline, visual pattern, and an extracted 5-color palette.

- **Compact Top-Bar Filter Console**: Designed for fast top-to-bottom browsing with clickable `All · Cell · Nature · Science · ★ Flagships` stat pills in the header, `/` quick-search focus + one-click topic chips (`CRISPR`, `Single-cell`, `Perovskite`, `Diffusion`, `Cryo-EM`, `Quantum`), a 68-journal selector, active filter breadcrumb tags, and a collapsible filter drawer bar to maximize gallery viewport space.
- **Full-Width Multi-View Gallery**: Switch seamlessly between **`Masonry`**, **`Grid`**, and high-density **`Compact Wall`** views, sorted **flagships first + newest date** by default, or by citations or title.
- **Clean Editorial Cards & Instant Palette Bar**: Each card features a publisher-accented header bar (`Cell` emerald / `Nature` crimson / `Science` blue) and `Fig. 1 / GA` tag completely above the figure canvas so plots are never occluded, plus a 5-segment palette bar with 1-click HEX and `Py` export.
- **Lightbox Inspector**: Inspect high-resolution figures with `🔍 1:1` zoom toggle, `←` / `→` keyboard navigation, `Esc` to close, full dimensions & caption, **Python / R / CSS** palette export, **Copy BibTeX**, and direct **DOI / PMC** links.
- **Bilingual (中 / EN), Themes & Shareable URLs**: Instant Chinese/English toggle, Light/Dark modes, and live URL query sync (e.g., `?family=cell&tier=flagship&y=2026`).
- **Official Publisher & PMC CDNs**: Full coverage of *Nature* flagship research articles alongside Open Access coverage across *Cell*, *Science*, and sub-journals; all figures link directly to Elsevier, Springer Nature, and AWS Open Data `pmc-oa-opendata` CDNs with complete DOI, PMCID, and source attribution.

---

## 📊 Dataset Scale

<!-- AUTO:SCALE:START -->
Currently indexing **8,270** figures from **2024–2026** (full *Nature* flagship coverage + Open Access across *Cell*, *Science*, and sub-journals), covering all **68 / 68** curated CNS flagship and sub-journals (last updated `2026-12-02`):

| Publisher Family | 2024 | 2025 | 2026 | Total Figures | ★ Flagships | Major Sub-journals | Broad OA Sub-journals |
|---|---:|---:|---:|---:|---:|---:|---:|
| 🟢 **Cell Press** | 389 | 541 | 1,110 | **2,040** | 888 | 1,122 (21 titles) | 30 (*iScience* / *Cell Rep*) |
| 🔴 **Nature Portfolio** | 1,185 | 1,726 | 2,502 | **5,413** | 3,622 | 1,761 (36 titles) | 30 (*Nat Commun*) |
| 🔵 **Science Family** | 277 | 293 | 247 | **817** | 151 | 74 (4 titles) | 592 (*Sci Adv*) |
| **Total** | **1,851** | **2,560** | **3,859** | **8,270** | **4,661** | **2,957** | **652** |

### Breakdown by Discipline

| Discipline | Count | Share | Scope & Quick Link |
|---|---:|---:|---|
| 🧬 **Life Sciences & Biomedical** (`bio-med`) | **4,693** | 56.7% | Structural biology, immunology, oncology, neuroscience, clinical & single-cell studies · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=bio-med) |
| ⚛️ **Physics, Optics & Engineering** (`phys-eng`) | **1,163** | 14.1% | Quantum computing, photonics, flexible electronics, robotics, astronomy · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=phys-eng) |
| 🧪 **Materials, Chemistry & Nano** (`mat-chem`) | **802** | 9.7% | Catalysis, synthesis, MOFs/COFs, polymers, nanoscience & device chemistry · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=mat-chem) |
| ⚡ **Energy, Earth & Environment** (`energy-env`) | **791** | 9.6% | Batteries, photovoltaics, electrocatalysis, climate & sustainability · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=energy-env) |
| 🤖 **AI & Computational Science** (`ai-comp`) | **523** | 6.3% | Foundation models, AI4Science, bioinformatics pipelines & scientific ML · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=ai-comp) |
| 🌐 **Interdisciplinary & Society** (`inter-soc`) | **298** | 3.6% | Human behavior, mental health, urban systems & interdisciplinary science · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=inter-soc) |

<details>
<summary>📚 <strong>Expand to view all 68 covered journals</strong></summary>

- **🟢 Cell Press (24 titles · 2,040 figures)**: *Cell* (888) · *Patterns* (107) · *Cancer Cell* (82) · *Cell Reports Medicine* (78) · *Cell Systems* (67) · *Molecular Cell* (67) · *Immunity* (66) · *Cell Genomics* (65) · *Neuron* (64) · *Current Biology* (62) · *Cell Chemical Biology* (60) · *Cell Stem Cell* (60) · *Med* (57) · *Cell Host & Microbe* (56) · *Developmental Cell* (53) · *Cell Metabolism* (43) · *Structure* (35) · *Chem* (30) · *Device* (28) · *iScience* (28) · *Joule* (21) · *Matter* (11) · *One Earth* (10) · *Cell Reports* (2)
- **🔴 Nature Portfolio (38 titles · 5,413 figures)**: *Nature* (3,622) · *Nature Methods* (133) · *Nature Medicine* (109) · *Nature Physics* (100) · *Nature Human Behaviour* (89) · *Nature Machine Intelligence* (76) · *Nature Chemistry* (68) · *Nature Aging* (58) · *Nature Mental Health* (57) · *Nature Astronomy* (56) · *Nature Genetics* (56) · *Nature Structural & Molecular Biology* (55) · *Nature Ecology & Evolution* (54) · *Nature Photonics* (54) · *Nature Chemical Biology* (52) · *Nature Geoscience* (52) · *Nature Materials* (46) · *Nature Climate Change* (45) · *Nature Microbiology* (45) · *Nature Nanotechnology* (45) · *Nature Plants* (42) · *Nature Cities* (37) · *Nature Computational Science* (34) · *Nature Neuroscience* (34) · *Nature Sustainability* (34) · *Nature Energy* (33) · *Nature Cancer* (31) · *Nature Cardiovascular Research* (31) · *Nature Cell Biology* (31) · *Nature Electronics* (31) · *Nature Catalysis* (30) · *Nature Communications* (30) · *Nature Synthesis* (30) · *Nature Biotechnology* (27) · *Nature Food* (25) · *Nature Immunology* (25) · *Nature Water* (21) · *Nature Biomedical Engineering* (15)
- **🔵 Science Family (6 titles · 817 figures)**: *Science Advances* (592) · *Science* (151) · *Science Translational Medicine* (35) · *Science Immunology* (31) · *Science Signaling* (7) · *Science Robotics* (1)

</details>
<!-- AUTO:SCALE:END -->

---

## 🧭 Visual Patterns

Pattern tags classify figures by visual communication structure rather than research topic alone:

<!-- AUTO:PATTERNS:START -->
| Pattern Tag | Count | Description & Best Use Case | Filter Link |
|---|---:|---|---|
| 🎯 `graphical-abstract` | **481** | Single-panel visual overview summarizing key findings (including Cell Press `fx1` graphics) | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=graphical-abstract) |
| 🔬 `mechanism` | **1,133** | Molecular pathways, catalytic cycles, cellular or neural signaling schematics | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=mechanism) |
| 📐 `pipeline` | **686** | Experimental workflows, computational architectures, model training pipelines | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=pipeline) |
| 🧩 `multipanel` | **5,073** | Classic multi-panel (`a/b/c/d`) composite Figure 1 blending schematics and key plots | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=multipanel) |
| 🗺️ `characterization` | **897** | Cryo-EM structures, spatial transcriptomics atlases, microscopy & global maps | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=characterization) |
<!-- AUTO:PATTERNS:END -->

---

## 🎨 Scientific Color Palettes

Click any swatch in a card's bottom color bar to copy its HEX code or hit `Py` to copy the full Python list (curated entries prioritize verified semantic role palettes with a direct `Agent JSON ↗` link). Open **✨ Curated & Agent** in the top header to browse all visually & pixel-verified CNS flagship palettes and layout blueprints, copy a ready-to-paste Agent prompt or static JSON URL in one click, or export **Python / R / CSS** from any card or Lightbox:

```python
# Exported from card "Py" or Lightbox -> "Python"
import seaborn as sns
palette = ["#2b5c8f", "#c84b31", "#2e8b57", "#d98c26", "#724e98"]
sns.set_palette(palette)
```

```r
# Exported from Lightbox -> "R"
library(ggplot2)
palette <- c("#2b5c8f", "#c84b31", "#2e8b57", "#d98c26", "#724e98")
scale_color_manual(values = palette)
```

---

## 🤖 Static Agent API (Beta)

To let scientific-plotting agents, CLI scripts, and external workflows consume visually verified CNS flagship palettes and structural layout references directly without a backend, the site publishes deterministic static JSON endpoints under `/api/v1/` (`schema_version: "1.0"`):

| Endpoint | Purpose | Live Example |
|---|---|---|
| `api/v1/index.json` | Lightweight discovery index (`id`, `journal`, `year`, `discipline`, `figure_type`, `item_api_url`, `primary_colors`) | [`index.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/index.json) |
| `api/v1/curated.json` | Full bundle containing all verified curated records in a single fetch | [`curated.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/curated.json) |
| `api/v1/items/{id}.json` | Per-figure detail endpoint with paper metadata, HD image URL, semantic color roles, and layout notes | [`nature-2025-pmc11711098.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/items/nature-2025-pmc11711098.json) |

### Single-Item Payload Example

```json
{
  "schema_version": "1.0",
  "id": "nature-2025-pmc11711098",
  "meta": {
    "title": "Accurate predictions on small data with a tabular foundation model",
    "journal": "Nature",
    "journal_tier": "flagship",
    "year": 2025,
    "discipline": "ai-comp",
    "figure_type": "pipeline"
  },
  "links": {
    "gallery_page": "https://daydayup-xq.github.io/cns-paper-figure-gallery/#fig=nature-2025-pmc11711098",
    "image_hd": "https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41586-024-08328-6/MediaObjects/41586_2024_8328_Fig1_HTML.png",
    "doi": "https://doi.org/10.1038/s41586-024-08328-6",
    "pmc": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11711098/"
  },
  "palette": {
    "roles": {
      "primary": ["#7BAFCD", "#FF9263", "#D5E0EF", "#DFEEE8"],
      "accent": "#FF9263",
      "neutral": "#7F7F7F",
      "background": "#FFFFFF"
    },
    "colorblind_safe": true
  },
  "reference": {
    "layout_notes": "上下两段式 AI 框架总览：上方左右并列浅蓝与浅薄荷圆角分区对照预训练与实测推理，下方按从左到右数据流展示表格输入、2D TabPFN 注意力层与预测分布直方图，以珊瑚橙高亮待预测目标条目。"
  }
}
```

- **Backward-Compatible Dual-Layer Palettes**: Unverified entries continue displaying auto-extracted `palette` swatches; verified entries carrying `palette_curated` (`status: "verified"`) display only curated role-ordered colors on gallery cards alongside a `✨ Curated` badge and direct `Agent JSON ↗` link.
- **Deterministic Regeneration**: After adding or editing `palette_curated` in `data/figures.json`, run:

```bash
python -X utf8 scripts/build_agent_api.py
python -X utf8 scripts/validate_gallery.py
```

---

## 🚀 Quick Start

Browse online: **[Live GitHub Pages Gallery](https://daydayup-xq.github.io/cns-paper-figure-gallery/)**

Run locally or refresh figures:

```bash
git clone https://github.com/daydayup-xq/cns-paper-figure-gallery.git
cd cns-paper-figure-gallery

# Option 1: Serve locally (or double-click index.html directly)
python -m http.server 8080

# Option 2: Incrementally harvest recent 3-year CNS figures (full Nature flagship + OA sub-journals, up to 500 new figures/run, flagship & major sub-journals first; requires requests & pillow)
python -X utf8 scripts/crawl_cns_figures.py --merge --max-new 500 --workers 32
python -X utf8 scripts/sync_readme_stats.py
python -X utf8 scripts/validate_gallery.py
```

- **Monthly Automated Updates**: Built-in GitHub Actions ([`update-figures.yml`](.github/workflows/update-figures.yml) & [`deploy-pages.yml`](.github/workflows/deploy-pages.yml)) automatically harvest up to 500 new CNS figures on the 1st of each month (03:00 UTC) with flagships and major sub-journals prioritized, synchronize `README.md` / `README.en.md` statistics, and redeploy GitHub Pages.

## 🗃️ Repository Structure

```text
├── index.html                  # Main gallery (top filter bar, multi-view gallery, Lightbox, Palette Studio, Support modal)
├── support.html                # Bilingual standalone support & sponsor partner page
├── README.md / README.en.md    # Chinese & English documentation (stats blocks auto-synced)
├── api/v1/
│   ├── index.json              # Lightweight curated Agent discovery index
│   ├── curated.json            # Full curated Agent dataset bundle
│   └── items/{id}.json         # Per-figure Agent JSON (metadata, role palette, layout notes)
├── assets/
│   ├── style.css / app.js      # Stylesheet & interactive client logic
│   ├── i18n.js                 # Bilingual (ZH / EN) localization dictionary
│   ├── figures.js              # Pre-bundled dataset for zero-backend loading
│   ├── logo.png / favicon.png  # Extracted C-N-S monogram emblem & browser icon
│   └── wechat-pay.jpg          # Author's WeChat Pay QR code
├── data/
│   ├── journals.json           # 68 curated CNS journal definitions & discipline mappings
│   └── figures.json            # Authoritative full figure metadata index (monthly updated, with optional palette_curated)
├── docs/                       # Hero poster & sponsor partner banners
├── scripts/
│   ├── crawl_cns_figures.py    # OpenAlex + NCBI E-Utilities + official CDN harvesting pipeline
│   ├── build_agent_api.py      # Deterministic generator for /api/v1/ and assets/figures.js
│   ├── sync_readme_stats.py    # Deterministic README badge & table synchronizer from data/figures.json
│   └── validate_gallery.py     # Integrity, Agent API, README sync, dimension & asset validator
└── .github/workflows/          # Pages deployment & monthly auto-update workflows
```

## ⚠️ Copyright

Paper metadata comes from [OpenAlex](https://openalex.org/) and [NCBI E-Utilities](https://www.ncbi.nlm.nih.gov/books/NBK25500/). No figure images are hosted in this repository; all figures link directly to official publisher CDNs at Elsevier (`ars.els-cdn.com`), Springer Nature (`media.springernature.com`), and AWS Open Data `pmc-oa-opendata` (`pmc-oa-opendata.s3.amazonaws.com`). Copyright remains with the original authors and publishers for non-commercial scholarly study and layout inspiration: Open Access articles retain their respective CC BY / OA licenses, while non-OA *Nature* flagship entries link directly to official publisher figure previews and original DOIs. All site code is licensed under the [MIT License](LICENSE).

## 📌 Citation

```bibtex
@misc{cns_paper_figure_gallery,
  title  = {CNS Paper Figure Gallery: An All-Discipline Gallery of Figure 1 and Graphical Abstracts from Cell, Nature, and Science},
  year   = {2026},
  url    = {https://github.com/daydayup-xq/cns-paper-figure-gallery}
}
```

<details>
<summary><strong>🖼️ Selected Showcase (Cell · Nature · Science Highlights)</strong></summary>

Browse the full continuously updated collection on the [Live Gallery](https://daydayup-xq.github.io/cns-paper-figure-gallery/). Click any paper title to open the publisher DOI:

| <a href="https://doi.org/10.1016/j.cell.2026.01.026"><img src="https://ars.els-cdn.com/content/image/1-s2.0-S0092867426001133-gr1.jpg" width="230"></a><br><sub><strong>Cell</strong> (2026) · <a href="https://doi.org/10.1016/j.cell.2026.01.026">PLANeT: Understanding and leveraging the genome of land plants for a sustainable future</a></sub> | <a href="https://doi.org/10.1038/s41586-025-09064-1"><img src="https://media.springernature.com/lw685/springer-static/image/art%3A10.1038%2Fs41586-025-09064-1/MediaObjects/41586_2025_9064_Fig1_HTML.png" width="230"></a><br><sub><strong>Nature</strong> (2026) · <a href="https://doi.org/10.1038/s41586-025-09064-1">Tracing the spread of Germanic languages using ancient genomics</a></sub> | <a href="https://doi.org/10.1126/science.adx4174"><img src="https://pmc-oa-opendata.s3.amazonaws.com/PMC12850507.1/nihms-2134378-f0001.jpg" width="230"></a><br><sub><strong>Science</strong> (2026) · <a href="https://doi.org/10.1126/science.adx4174">Inherited resilience to clonal hematopoiesis by modifying stem cell RNA regulation</a></sub> |
|---|---|---|
| <a href="https://doi.org/10.1016/j.ccell.2026.05.008"><img src="https://ars.els-cdn.com/content/image/1-s2.0-S1535610826002539-gr1.jpg" width="230"></a><br><sub><strong>Cancer Cell</strong> (2026) · <a href="https://doi.org/10.1016/j.ccell.2026.05.008">Pathogenesis of diffuse large B cell lymphoma proteogenotypes</a></sub> | <a href="https://doi.org/10.1038/s43587-026-01125-y"><img src="https://media.springernature.com/lw685/springer-static/image/art%3A10.1038%2Fs43587-026-01125-y/MediaObjects/43587_2026_1125_Fig1_HTML.png" width="230"></a><br><sub><strong>Nature Aging</strong> (2026) · <a href="https://doi.org/10.1038/s43587-026-01125-y">A unifying model of stem cell dynamics explains age-related methylation patterns across mammals</a></sub> | <a href="https://doi.org/10.1126/sciimmunol.ads9407"><img src="https://pmc-oa-opendata.s3.amazonaws.com/PMC12922763.1/nihms-2138343-f0001.jpg" width="230"></a><br><sub><strong>Science Immunology</strong> (2026) · <a href="https://doi.org/10.1126/sciimmunol.ads9407">The OAS–RNase L pathway: Insights from experiments of nature</a></sub> |

</details>

## ♡ Support the Author

### Buy the Author a Coffee ☕

If this gallery helped you find figure layout and color palette inspiration, feel free to support ongoing curation, automated updates, and tool maintenance.

<table>
  <tr>
    <td align="center" valign="top"><strong>WeChat Pay</strong><br><a href="assets/wechat-pay.jpg"><img src="assets/wechat-pay.jpg" alt="WeChat Pay QR code, click to view full image" width="220"></a></td>
    <td align="center" valign="top"><strong>Sponsor Partner · XQAI</strong><br><a href="https://xqai.top"><img src="docs/xqai-banner.svg" alt="XQAI Self-Service AI Membership Center" width="320"></a><br><br><sub>24/7 Self-Service ChatGPT Plus / Pro Recharge: <a href="https://xqai.top"><strong>https://xqai.top ↗</strong></a></sub></td>
  </tr>
</table>

<sub>Click the WeChat QR code to view full size, or visit the web <a href="https://daydayup-xq.github.io/cns-paper-figure-gallery/support.html">Support Page ↗</a>.</sub>

Tips are completely voluntary and any amount is appreciated. Starring on GitHub, sharing with colleagues, and opening issues help just as much!

## 🙏 Acknowledgments

- **Inspiration**: This project was deeply inspired by [Top-Conf Figure Gallery (`qwdwqfwq/topconf-paper-figure-gallery`)](https://github.com/qwdwqfwq/topconf-paper-figure-gallery) in its open-source curation model, gallery workflow, and user-facing presentation. Sincere thanks to its author for pioneering such a helpful resource for the research community.
- **Open Scholarly Data**: Grateful to [OpenAlex](https://openalex.org/) for open bibliographic metadata APIs, and to [NCBI E-Utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) and the [PubMed Central Open Access Subset](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) for open-access full-text XML and figure resources.
- **Community**: Thanks to all researchers and open-source contributors advancing reproducible scientific visualization.

