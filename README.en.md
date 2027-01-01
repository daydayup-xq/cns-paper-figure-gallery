<div align="center">

<p align="center">🌐 <a href="README.md">简体中文</a> · <strong>English</strong></p>

<img src="docs/banner.png" alt="CNS Paper Figure Gallery Banner" width="920">

# 🎨 CNS Paper Figure Gallery
### Figure 1 / GA & Experimental Result Plates from Cell, Nature, and Science · All Disciplines · Drop-URL AI Search · Monthly Updated

### 💖 Sponsorship and resource support

**Keep scientific figure inspiration open and help make curated visual design & palettes accessible across all disciplines.**

Individuals and organizations are welcome to support ongoing figure curation, automated monthly updates, and palette tools via **tips, AI model/API credits, or cloud compute**. Starring the repo, suggesting journals, and sharing with labmates are also warmly appreciated!

**♡ Support the author: [Jump to WeChat Pay QR](#-support-the-author) · Online Support Page: [support.html](https://daydayup-xq.github.io/cns-paper-figure-gallery/support.html)**

[![Website](https://img.shields.io/website?down_color=lightgrey&label=Gallery&up_color=blue&up_message=online&url=https://daydayup-xq.github.io/cns-paper-figure-gallery/)](https://daydayup-xq.github.io/cns-paper-figure-gallery/)
<!-- AUTO:BADGES:START -->
![Hero Figures](https://img.shields.io/badge/hero%20figures-8%2C770-orange)
[![Result Figures](https://img.shields.io/badge/result%20plates-5%2C078-blue)](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results)
![Flagship·Subjournal·OA](https://img.shields.io/badge/Flagship%C2%B7Sub%C2%B7OA-4842%C2%B73276%C2%B7652-gold)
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

Before drawing your paper's Figure 1 or experimental result plates, see how Cell, Nature, and Science compose and color theirs.  
Covers both Hero Figures (`Fig. 1 / GA`) and Experimental Result Plates (`Fig. 2–4`), with multi-dimensional filtering, extracted 5-color palettes, and **drop-the-URL AI figure search**. Pure static, zero build, works offline.

[🌐 Live Gallery](https://daydayup-xq.github.io/cns-paper-figure-gallery/) ·
[⚡ Companion: CNS Skills](https://github.com/daydayup-xq/cns-skills) ·
[🤖 Drop URL to AI](#-drop-the-url-to-any-ai-to-find-cns-reference-figures) ·
[🎨 Color Palettes](#-scientific-color-palettes) ·
[🤖 Static Agent API](#-static-agent-api-beta) ·
[📊 Dataset Scale](#-dataset-scale) ·
[📺 Tutorials & Community](#-video-tutorials--community) ·
[♡ Support the Author](#-support-the-author)

</div>

> **⚡ Companion Open-Source Suite · [CNS Skills (MIT)](https://github.com/daydayup-xq/cns-skills)** ([Website ↗](https://daydayup-xq.github.io/cns-skills/)): After picking a CNS layout and extracted HEX palette here, let Claude Code, Codex, Antigravity, or Cursor draw **exact-millimeter Nature / Cell / Science vector figures (PDF/SVG/PNG & editable PPTX)**, manage long-horizon experiments, and draft manuscripts — paste `https://github.com/daydayup-xq/cns-skills` into your agent for a one-sentence install!

---

## 🤖 Drop the URL to Any AI to Find CNS Reference Figures

You don't need to memorize API endpoints — **simply paste the homepage URL into ChatGPT, Claude, Codex, Kimi, or DeepSeek and describe the figure you want**:

- **Default homepage URL (recommended)**: `https://daydayup-xq.github.io/cns-paper-figure-gallery/`  
  The homepage embeds `llms.txt`, `manifest.json`, JSON-LD `SearchAction`, and `<noscript>` discovery links so AI fetchers automatically route to tiny `<100 KB` JSON shards instead of loading multi-MB frontend bundles.
- **Direct 1-step URLs** (for agents fetching raw text/JSON or driving a JS browser):
  - LLM entry guide (no JS required): `https://daydayup-xq.github.io/cns-paper-figure-gallery/llms.txt`
  - JS-browser JSON search endpoint: `https://daydayup-xq.github.io/cns-paper-figure-gallery/agent.html?q=umap&format=json`

### Copy-Paste Prompt Examples

1. **Find Hero `Fig. 1` architecture / pipeline references**:
   > Using `https://daydayup-xq.github.io/cns-paper-figure-gallery/`, find 5 *Nature* or *Science* flagship `Fig. 1` pipeline/architecture plates in `ai-comp`. Return high-res image URLs, extracted HEX palettes, and layout takeaways.
2. **Find `Fig. 2–4` experimental result plates (e.g. UMAP / heatmaps / batteries / perovskites)**:
   > Using `https://daydayup-xq.github.io/cns-paper-figure-gallery/`, find 5 experimental result plates (`results`) featuring `UMAP` or heatmaps, plus perovskite solar/battery references, ranked by flagship tier and latest date.
3. **Filter by discipline + color family and generate plotting code**:
   > Pick a `mat-chem` reference in the `blue-teal` color family from `https://daydayup-xq.github.io/cns-paper-figure-gallery/`, explain its panel hierarchy, and write ready-to-run `matplotlib` / `ggplot2` plotting code matching its palette.

> Looking for shard templates, enum IDs, or the zero-dependency CLI (`scripts/search_figures.py`)? See [Full Static Agent API & CLI Reference ↓](#-static-agent-api-beta).

---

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

**CNS Paper Figure Gallery** continuously curates main **Hero Figures (`Figure 1` / `Graphical Abstract`)** and **Flagship & Major Sub-journal Experimental Result Plates (`Fig. 2–4`)** from recent articles in **Cell, Nature, and Science** plus **65 specialty & OA sub-journals** (live counts and breakdowns are shown in the badges above and [📊 Dataset Scale](#-dataset-scale)). Every card links to the original DOI / PMC article with publisher family, journal tier, discipline, full-plate visual paradigm, and extracted 5-color palettes.

- **Dual Sections + Sub-50ms Instant Boot**: Switch seamlessly between **`📐 Hero Figures (Fig. 1 / GA)`** and **`📊 Result Figures (Fig. 2–6)`**; powered by an ultra-light startup bundle (`boot.js`) and lazy-loaded compact tuple indices (`hero-index.js` / `results-index.js`) with O(N) zero-sort filtering and CSS `content-visibility: auto`.
- **Compact Filter Console & Color-First Discovery**: Clickable `All · Cell · Nature · Science · ★ Flagships` stat pills, 6 one-click **Color Family swatches**, quick topic chips, 68-journal selector, **🎲 Inspire Me** shuffle mode, and active breadcrumb tags.
- **Same-Paper Multi-Figure Lightbox & AI Plot Export**: Inspect high-res figures with `🔍 1:1` zoom, switch across `[Fig. 1] [Fig. 2] [Fig. 3] [Fig. 4]` of the same paper inside the Lightbox, and copy ready-to-run **Python (`matplotlib/seaborn`) / R (`ggplot2`) / CSS**, **`🤖 AI Plot Prompt`**, or **BibTeX** in one click.
- **Saved Reference Board (`★ Saved Board`)**: Bookmark plates into `localStorage`, generate shareable `?saved=...` board links for colleagues, or export a multi-figure AI reference brief.
- **Bilingual (中 / EN), Themes & Shareable URLs**: Instant Chinese/English toggle, Light/Dark modes, and live URL query sync (e.g., `?section=results&family=nature&pattern=omics-matrix`).
- **Drop-URL AI Fast Search**: Ships with `llms.txt` auto-discovery, `manifest.json`, 1-hop facet/topic shards (`<100 KB`), a 2-hop inverted index over the full library, and `agent.html?q=...&format=json`, so pasting the gallery URL into any AI assistant retrieves exact CNS reference plates and HEX palettes in 1–2 hops.
- **Official Publisher & PMC CDNs**: Full coverage of *Nature* flagship research articles alongside Open Access coverage across *Cell*, *Science*, and sub-journals; all figures link directly to Elsevier, Springer Nature, and AWS Open Data `pmc-oa-opendata` CDNs with complete DOI, PMCID, and source attribution.

---

## 📊 Dataset Scale

<!-- AUTO:SCALE:START -->
Currently indexing **8,770 Hero figures (Fig. 1 / GA)** and **5,078 Flagship & Major Sub-journal Experimental Result plates (Fig. 2–4)** from **2024–2026** (full *Nature* flagship coverage + Open Access across *Cell*, *Science*, and sub-journals), covering all **68 / 68** curated CNS flagship and sub-journals (last updated `2027-01-01`):

| Publisher Family | 2024 | 2025 | 2026 | Total Figures | ★ Flagships | Major Sub-journals | Broad OA Sub-journals |
|---|---:|---:|---:|---:|---:|---:|---:|
| 🟢 **Cell Press** | 389 | 554 | 1,326 | **2,269** | 976 | 1,263 (21 titles) | 30 (*iScience* / *Cell Rep*) |
| 🔴 **Nature Portfolio** | 1,185 | 1,745 | 2,749 | **5,679** | 3,713 | 1,936 (36 titles) | 30 (*Nat Commun*) |
| 🔵 **Science Family** | 277 | 294 | 251 | **822** | 153 | 77 (4 titles) | 592 (*Sci Adv*) |
| **Total** | **1,851** | **2,593** | **4,326** | **8,770** | **4,842** | **3,276** | **652** |

### Experimental Result Figures (Fig. 2–4 Flagship & Major Sub-journals)

Indexing **2,653** flagship + **2,425** major sub-journal plates across **64** CNS titles:

| Result Visual Paradigm | 🟢 Cell | 🔴 Nature | 🔵 Science | Total | Browse |
|---|---:|---:|---:|---:|---|
| 📈 **Quantitative & Benchmark** (`quantitative-benchmark`) | 583 | 927 | 213 | **1,723** | [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=quantitative-benchmark) |
| 🧬 **Omics, Matrix & Network** (`omics-matrix`) | 371 | 349 | 133 | **853** | [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=omics-matrix) |
| 🔬 **Imaging & Characterization** (`imaging-characterization`) | 450 | 649 | 171 | **1,270** | [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=imaging-characterization) |
| 🧊 **3D Structure & Conformation** (`structural-molecular`) | 78 | 142 | 75 | **295** | [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=structural-molecular) |
| 🗺️ **Spatial & Spatiotemporal** (`spatial-system`) | 103 | 351 | 23 | **477** | [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=spatial-system) |
| ⚙️ **Mechanism & Theory Validation** (`mechanism-validation`) | 201 | 193 | 66 | **460** | [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=mechanism-validation) |
| **Total** | **1,786** | **2,611** | **681** | **5,078** | [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results) |

### Breakdown by Discipline

| Discipline | Count | Share | Scope & Quick Link |
|---|---:|---:|---|
| 🧬 **Life Sciences & Biomedical** (`bio-med`) | **5,014** | 57.2% | Structural biology, immunology, oncology, neuroscience, clinical & single-cell studies · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=bio-med) |
| ⚛️ **Physics, Optics & Engineering** (`phys-eng`) | **1,198** | 13.7% | Quantum computing, photonics, flexible electronics, robotics, astronomy · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=phys-eng) |
| 🧪 **Materials, Chemistry & Nano** (`mat-chem`) | **854** | 9.7% | Catalysis, synthesis, MOFs/COFs, polymers, nanoscience & device chemistry · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=mat-chem) |
| ⚡ **Energy, Earth & Environment** (`energy-env`) | **837** | 9.5% | Batteries, photovoltaics, electrocatalysis, climate & sustainability · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=energy-env) |
| 🤖 **AI & Computational Science** (`ai-comp`) | **556** | 6.3% | Foundation models, AI4Science, bioinformatics pipelines & scientific ML · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=ai-comp) |
| 🌐 **Interdisciplinary & Society** (`inter-soc`) | **311** | 3.5% | Human behavior, mental health, urban systems & interdisciplinary science · [Browse ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=inter-soc) |

<details>
<summary>📚 <strong>Expand to view all 68 covered journals</strong></summary>

- **🟢 Cell Press (24 titles · 2,269 figures)**: *Cell* (976) · *Patterns* (114) · *Cancer Cell* (91) · *Cell Reports Medicine* (87) · *Cell Systems* (76) · *Molecular Cell* (76) · *Immunity* (75) · *Cell Genomics* (74) · *Neuron* (73) · *Current Biology* (71) · *Cell Chemical Biology* (68) · *Cell Stem Cell* (67) · *Med* (65) · *Cell Host & Microbe* (64) · *Developmental Cell* (61) · *Cell Metabolism* (52) · *Structure* (43) · *Chem* (35) · *Device* (29) · *iScience* (28) · *Joule* (21) · *Matter* (11) · *One Earth* (10) · *Cell Reports* (2)
- **🔴 Nature Portfolio (38 titles · 5,679 figures)**: *Nature* (3,713) · *Nature Methods* (139) · *Nature Medicine* (115) · *Nature Physics* (104) · *Nature Human Behaviour* (92) · *Nature Machine Intelligence* (81) · *Nature Chemistry* (73) · *Nature Aging* (64) · *Nature Genetics* (61) · *Nature Mental Health* (61) · *Nature Structural & Molecular Biology* (60) · *Nature Astronomy* (59) · *Nature Ecology & Evolution* (59) · *Nature Photonics* (58) · *Nature Chemical Biology* (57) · *Nature Geoscience* (57) · *Nature Materials* (51) · *Nature Climate Change* (50) · *Nature Microbiology* (50) · *Nature Nanotechnology* (50) · *Nature Plants* (47) · *Nature Cities* (41) · *Nature Computational Science* (39) · *Nature Neuroscience* (39) · *Nature Sustainability* (39) · *Nature Energy* (38) · *Nature Cancer* (36) · *Nature Cardiovascular Research* (36) · *Nature Cell Biology* (36) · *Nature Electronics* (36) · *Nature Catalysis* (35) · *Nature Synthesis* (35) · *Nature Biotechnology* (32) · *Nature Communications* (30) · *Nature Food* (30) · *Nature Immunology* (30) · *Nature Water* (26) · *Nature Biomedical Engineering* (20)
- **🔵 Science Family (6 titles · 822 figures)**: *Science Advances* (592) · *Science* (153) · *Science Translational Medicine* (36) · *Science Immunology* (32) · *Science Signaling* (8) · *Science Robotics* (1)

</details>
<!-- AUTO:SCALE:END -->

---

## 🧭 Visual Patterns

Pattern tags classify figures by visual communication structure rather than research topic alone:

<!-- AUTO:PATTERNS:START -->
| Pattern Tag | Count | Description & Best Use Case | Filter Link |
|---|---:|---|---|
| 🎯 `graphical-abstract` | **563** | Single-panel visual overview summarizing key findings (including Cell Press `fx1` graphics) | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=graphical-abstract) |
| 🔬 `mechanism` | **1,697** | Molecular pathways, catalytic cycles, cellular or neural signaling schematics | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=mechanism) |
| 📐 `pipeline` | **1,060** | Experimental workflows, computational architectures, model training pipelines | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=pipeline) |
| 📊 `multipanel` | **4,413** | Classic composite Figure 1 discovery overview blending conceptual hooks & key data plots | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=multipanel) |
| 🗺️ `characterization` | **1,037** | Cryo-EM structures, spatial transcriptomics atlases, microscopy & global maps | [Filter ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=characterization) |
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

So users can drop the gallery URL straight into ChatGPT, Claude, Codex, or any scientific-plotting agent with zero backend, zero auth, and CORS-friendly static JSON, the site exposes **`llms.txt` auto-discovery**, **sharded full-library fast search (`schema_version: "1.1"`)**, an **interactive/JSON search page (`agent.html`)**, and **verified flagship palettes (`schema_version: "1.0"`)**:

| Endpoint | Purpose | Live Example |
|---|---|---|
| `llms.txt` | **LLM Entry Guide**: 1-hop / 2-hop recipes, valid enum IDs, top 30 topic shortcuts & 10-line Python snippet | [`llms.txt`](https://daydayup-xq.github.io/cns-paper-figure-gallery/llms.txt) |
| `api/v1/manifest.json` | Machine-readable manifest (live counts, taxonomy, facet URL templates & shard stats, `schema_version: "1.1"`) | [`manifest.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/manifest.json) |
| `api/v1/search/facets/*.json` | **1-hop facet shards**: ranked leaderboards by `section × (discipline / pattern / color / family)` and cross-facets (`<100 KB`) | [`hero-disc-ai-comp-pat-pipeline.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/search/facets/hero-disc-ai-comp-pat-pipeline.json) |
| `api/v1/search/topics.json` & `topics/{slug}.json` | **1-hop topic & chart-element shards** (`umap`, `crispr`, `perovskite`, `cryo-em`, etc., balanced Hero+Result Top 50) | [`topics.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/search/topics.json) |
| `api/v1/search/terms/{xx}.json` & `docs/{cc}.json` | **2-hop inverted index**: fetch 2-char prefix term shard (up to 24 ranked doc IDs), then load `docs/{doc//200:02d}.json` | [`fe.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/search/terms/fe.json) |
| `agent.html?q=...&format=json` | **Interactive / JS-browser search endpoint** supporting `q`, `section`, `discipline`, `pattern`, `color`, `tier`, `limit`, `format=json` | [`agent.html?q=umap&section=results&limit=5`](https://daydayup-xq.github.io/cns-paper-figure-gallery/agent.html?q=umap&section=results&limit=5) |
| `api/v1/index.json` | Lightweight curated discovery index (v1.0 backward-compatible) | [`index.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/index.json) |
| `api/v1/curated.json` | Full bundle containing all verified curated records in a single fetch | [`curated.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/curated.json) |
| `api/v1/items/{id}.json` | Per-figure detail endpoint with paper metadata, HD image URL, semantic color roles, and layout notes | [`nature-2025-pmc11711098.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/items/nature-2025-pmc11711098.json) |

### Zero-Dependency CLI Lookup (Local or HTTPS)

```bash
# Query local api/v1/search/ shards (pass --remote to query live GitHub Pages over HTTPS)
python -X utf8 scripts/search_figures.py --section hero --discipline ai-comp --pattern pipeline --limit 5
python -X utf8 scripts/search_figures.py --q "umap" --section results --limit 5 --json
python -X utf8 scripts/search_figures.py --q "ferroelectric" --limit 5 --remote
```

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
python -X utf8 scripts/build_agent_search.py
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

# Option 2: Incrementally harvest Hero & Result figures (requires requests & pillow)
python -X utf8 scripts/crawl_cns_figures.py --merge --max-new 500 --workers 32
python -X utf8 scripts/crawl_result_figures.py --merge --tiers flagship subjournal --max-new 300 --workers 24
python -X utf8 scripts/build_frontend_bundles.py
python -X utf8 scripts/build_agent_search.py
python -X utf8 scripts/sync_readme_stats.py
python -X utf8 scripts/validate_gallery.py
```

- **Monthly Automated Updates**: Built-in GitHub Actions ([`update-figures.yml`](.github/workflows/update-figures.yml) & [`deploy-pages.yml`](.github/workflows/deploy-pages.yml)) automatically harvest up to 500 new Hero figures and up to 300 flagship & major sub-journal Result figures on the 1st of each month (03:00 UTC), rebuild the lightweight frontend bundles, synchronize `README.md` / `README.en.md` statistics, and redeploy GitHub Pages.

## 🗃️ Repository Structure

```text
├── index.html                  # Main gallery (Dual Section tabs, Color Discovery, Lightbox, Saved Board)
├── agent.html                  # Interactive / ?format=json fast-search page for JS agents
├── llms.txt                    # LLM auto-discovery guide (1-hop / 2-hop recipes & enums)
├── support.html                # Bilingual standalone support & sponsor partner page
├── README.md / README.en.md    # Chinese & English documentation (stats blocks auto-synced)
├── api/v1/
│   ├── manifest.json           # Machine-readable fast-search manifest (schema 1.1)
│   ├── index.json              # Lightweight curated Agent discovery index (v1.0)
│   ├── curated.json            # Full curated Agent dataset bundle (v1.0)
│   ├── items/{id}.json         # Per-figure Agent JSON (metadata, role palette, layout notes)
│   └── search/
│       ├── facets/*.json       # 1-hop facet & cross-facet leaderboards
│       ├── topics.json         # 1-hop curated topic & chart-element index
│       ├── topics/{slug}.json  # Balanced Hero+Result topic shards (Top 50)
│       ├── terms/{xx}.json     # 2-char prefix inverted index shards (Top 24 doc IDs)
│       └── docs/{cc}.json      # Compact chunked doc store (200 docs/chunk)
├── assets/
│   ├── style.css / app.js      # Stylesheet & event-delegated fast client engine (content-visibility)
│   ├── i18n.js                 # Bilingual (ZH / EN) localization dictionary
│   ├── boot.js                 # Instant startup bundle (counts, first viewport rows, curated entries)
│   ├── hero-index.js           # Async packed tuple bundle for all Hero figures
│   ├── results-index.js        # Lazy-loaded packed tuple bundle for Experimental Result plates
│   ├── logo.png / favicon.png  # Extracted C-N-S monogram emblem & browser icon
│   └── wechat-pay.jpg          # Author's WeChat Pay QR code
├── data/
│   ├── journals.json           # 68 curated CNS journals, visual paradigms & color families
│   ├── figures.json            # Authoritative Hero figure metadata index (with optional palette_curated)
│   └── result_figures.json     # Authoritative Flagship & Sub-journal Experimental Result plates (Fig. 2–4)
├── docs/                       # Hero poster & sponsor partner banners
├── scripts/
│   ├── crawl_cns_figures.py    # OpenAlex + NCBI E-Utilities + official CDN Hero harvesting pipeline
│   ├── crawl_result_figures.py # Flagship & sub-journal Fig. 2–4 result plates + PMC S3 JATS caption pipeline
│   ├── build_agent_api.py      # Deterministic generator for /api/v1/ (v1.0)
│   ├── build_agent_search.py   # Builds /api/v1/search/ shards, manifest.json & llms.txt
│   ├── search_figures.py       # Zero-dependency local / HTTPS (--remote) fast-search CLI
│   ├── build_frontend_bundles.py # Generates boot.js, hero-index.js, results-index.js & 6-bit color masks
│   ├── sync_readme_stats.py    # Deterministic README badge & table synchronizer from data/*.json
│   └── validate_gallery.py     # Dual-dataset, bundle, Agent API & README sync validator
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

## 📺 Video Tutorials & Community

- **Monthly CNS Figure Teardowns & AI Workflows (Douyin)**: Follow **[晓庆在学习（读博版）↗](https://www.douyin.com/user/MS4wLjABAAAAJ1JAmqyZ45QsjJGThwosaf_tHrKzCD_ygkWyB-0I1no)**
- **Companion Open-Source Suite (MIT)**: **[CNS Skills (`daydayup-xq/cns-skills`) ↗](https://github.com/daydayup-xq/cns-skills)** · **[Live Website ↗](https://daydayup-xq.github.io/cns-skills/)** — pairs natively with this gallery to produce publication-grade Fig. 1 and composite result figures.
- **Suggest Journals or Palettes**: Open a [GitHub Issue](https://github.com/daydayup-xq/cns-paper-figure-gallery/issues) anytime.

<!-- Optional QR code slots: drop docs/douyin-qr.png and docs/wechat-group-qr.png and uncomment below:
<table>
  <tr>
    <td align="center"><b>Video Tutorials (Douyin)</b><br><img src="docs/douyin-qr.png" width="200" alt="Douyin QR"></td>
    <td align="center"><b>Research Figure Community</b><br><img src="docs/wechat-group-qr.png" width="200" alt="WeChat Group QR"></td>
  </tr>
</table>
-->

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

## ⭐ Star History

<a href="https://www.star-history.com/#daydayup-xq/cns-paper-figure-gallery&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=daydayup-xq/cns-paper-figure-gallery&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=daydayup-xq/cns-paper-figure-gallery&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=daydayup-xq/cns-paper-figure-gallery&type=Date" />
 </picture>
</a>

## 🙏 Acknowledgments

- **Inspiration**: This project was deeply inspired by [Top-Conf Figure Gallery (`qwdwqfwq/topconf-paper-figure-gallery`)](https://github.com/qwdwqfwq/topconf-paper-figure-gallery) in its open-source curation model, gallery workflow, and user-facing presentation. Sincere thanks to its author for pioneering such a helpful resource for the research community.
- **Open Scholarly Data**: Grateful to [OpenAlex](https://openalex.org/) for open bibliographic metadata APIs, and to [NCBI E-Utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) and the [PubMed Central Open Access Subset](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) for open-access full-text XML and figure resources.
- **Community**: Thanks to all researchers and open-source contributors advancing reproducible scientific visualization.

