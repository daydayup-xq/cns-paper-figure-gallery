<div align="center">

<p align="center">🌐 <strong>简体中文</strong> · <a href="README.en.md">English</a></p>

<img src="docs/banner.png" alt="CNS 顶刊论文主图灵感画廊横幅" width="920">

# 🎨 CNS 顶刊论文主图灵感画廊
### Cell · Nature · Science 正刊与子刊论文主图与实验结果图画廊 · 全学科 · 发网址即可让 AI 找对标图 · 持续月更

### 💖 寻求赞助与资源支持

**让科研绘图灵感持续开放，让全学科配色与版式参考触手可及。**

欢迎个人与机构提供 **资金赞赏、AI 模型 / API 额度或云算力支持**，用于支持图库持续扩展、每月自动采集维护与配色工具迭代。也欢迎通过点 Star、推荐期刊或分享给课题组同伴支持本项目！

**♡ 个人赞赏支持：[跳转赞赏码](#-支持作者) · 在线支持页：[support.html](https://daydayup-xq.github.io/cns-paper-figure-gallery/support.html)**

[![Website](https://img.shields.io/website?down_color=lightgrey&label=Gallery&up_color=blue&up_message=online&url=https://daydayup-xq.github.io/cns-paper-figure-gallery/)](https://daydayup-xq.github.io/cns-paper-figure-gallery/)
<!-- AUTO:BADGES:START -->
![Hero Figures](https://img.shields.io/badge/hero%20figures-8%2C770-orange)
[![Result Figures](https://img.shields.io/badge/result%20plates-5%2C078-blue)](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results)
![Flagship·Subjournal·OA](https://img.shields.io/badge/Flagship%C2%B7Sub%C2%B7OA-4842%C2%B73276%C2%B7652-gold)
[![Curated Palettes](https://img.shields.io/badge/curated%20palettes-10-teal)](#-agent-静态接口beta)
![Journals](https://img.shields.io/badge/journals-Cell%C2%B7Nature%C2%B7Science%20(68)-purple)
![Years](https://img.shields.io/badge/years-2024--2026-success)
<!-- AUTO:BADGES:END -->
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](scripts/crawl_cns_figures.py)
[![License: MIT](https://img.shields.io/badge/code%20license-MIT-green.svg)](LICENSE)
[![Images license](https://img.shields.io/badge/images-Official%20CDN%20%2F%20OA-yellow.svg)](#-%E7%89%88%E6%9D%83)
![Last commit](https://img.shields.io/github/last-commit/daydayup-xq/cns-paper-figure-gallery)
![Stars](https://img.shields.io/github/stars/daydayup-xq/cns-paper-figure-gallery?style=social)

<p align="center">🌐 <strong>简体中文</strong> · <a href="README.en.md">English</a></p>

画论文主图和实验结果图前，先看 Cell、Nature、Science 怎么排版与配色。  
覆盖主图（`Fig. 1 / GA`）与实验结果大图（`Fig. 2–4`），支持多维筛选、色卡直取，并可**直接把网址发给 AI 检索对标图**。纯静态、零构建、可离线打开。

[🌐 在线画廊](https://daydayup-xq.github.io/cns-paper-figure-gallery/) ·
[⚡ 配套 CNS Skills](https://github.com/daydayup-xq/cns-skills) ·
[🤖 发给 AI 找对标图](#-发个网址让-ai-帮你找-cns-对标图) ·
[🎨 实测色卡提取](#-实测色卡提取) ·
[🤖 Agent 静态接口](#-agent-静态接口beta) ·
[📊 收录规模](#-收录规模) ·
[📺 教程与社区](#-视频教程与社区) ·
[♡ 支持作者](#-支持作者)

</div>

> **⚡ 姊妹开源项目 · [CNS Skills（MIT 开源）](https://github.com/daydayup-xq/cns-skills)**（[在线官网 ↗](https://daydayup-xq.github.io/cns-skills/)）：在本画廊挑好顶刊版式与实测 HEX 色卡后，想让 Claude Code / Codex / Antigravity / Cursor 直接帮你画出 **Nature / Cell / Science 精确毫米矢量图（PDF/SVG/PNG/可编辑 PPTX）**、管好长程实验并完成顶刊风格写作与盲审？直接把 `https://github.com/daydayup-xq/cns-skills` 发给你的 Agent 一句话安装即可与本画廊原生联动！

---

## 🤖 发个网址，让 AI 帮你找 CNS 对标图

日常使用时不需要手动翻接口文档——**直接把画廊首页网址粘贴给 ChatGPT、Claude、Codex、Kimi 或 DeepSeek，再描述你的需求即可**：

- **通用默认入口（推荐）**：`https://daydayup-xq.github.io/cns-paper-figure-gallery/`  
  首页已内置 `llms.txt`、`manifest.json`、JSON-LD `SearchAction` 与 `<noscript>` 引导，AI 读取首页后会自动路由到 `<100 KB` 的轻量静态分片，避免拉取数 MB 的前端全量数据。
- **更省一步的直达入口**（适用于支持直接抓取文本/JSON 或自带浏览器的 Agent）：
  - 文本/通用 LLM 首读指南：`https://daydayup-xq.github.io/cns-paper-figure-gallery/llms.txt`
  - 浏览器/JS Agent JSON 搜索：`https://daydayup-xq.github.io/cns-paper-figure-gallery/agent.html?q=关键词&format=json`

### 可直接复制的提问示例

1. **找论文主图 `Fig. 1` 架构 / 流程图对标**：
   > 去 `https://daydayup-xq.github.io/cns-paper-figure-gallery/` 帮我找 5 张 AI 与计算科学方向的 *Nature* / *Science* 正刊 `Fig. 1` 架构流程图（`pipeline`），给出高清原图链接、实测 HEX 色卡和排版特点。
2. **找实验结果大图 `Fig. 2–4`（如 UMAP / 热图 / 电池 / 钙钛矿）**：
   > 去 `https://daydayup-xq.github.io/cns-paper-figure-gallery/` 帮我找 5 张实验结果图（`results`）里含 `UMAP` 或热图的顶刊大图，以及钙钛矿电池相关参考图，按正刊优先和最新日期整理链接与色板。
3. **按学科 + 色系筛选并直接生成绘图代码**：
   > 参考 `https://daydayup-xq.github.io/cns-paper-figure-gallery/` 中材料化学方向（`mat-chem`）、蓝青色系（`blue-teal`）的顶刊参考图配色与布局，帮我写一段可直接运行的 `matplotlib` / `ggplot2` 绘图代码。

> 需要查看全部接口字段、1 跳/2 跳分片规则与命令行客户端 `scripts/search_figures.py`，请跳转 [完整静态 Agent 接口文档与命令行工具 ↓](#-agent-静态接口beta)。

---

## 🤝 赞助伙伴

感谢以下赞助伙伴为本项目生态与科研效率工具提供支持。点击横幅或链接即可访问，完整说明可展开查看。

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://xqai.top"><strong>XQAI · AI 会员自助充值中心</strong></a><br>
      <a href="https://xqai.top"><img src="docs/xqai-banner.svg" alt="XQAI AI 会员自助充值中心 — ChatGPT Plus / Pro" width="430"></a><br>
      <sub>ChatGPT Plus / Pro 24 小时自助充值 · 无需密码｜<a href="https://xqai.top"><strong>访问 xqai.top ↗</strong></a></sub>
      <details>
        <summary><sub>详细介绍与使用说明</sub></summary>
        <p>感谢 <strong>XQAI (https://xqai.top)</strong> 对本项目的赞助支持！</p>
        <ul>
          <li><strong>安全自助充值，告别代充风险</strong>：全程官方卡密自助操作，<b>无需向第三方提供账号密码</b>，避免手工代充导致的封号与隐私风险。</li>
          <li><strong>24 小时全自动开通/续费</strong>：支持 ChatGPT Plus 与 ChatGPT Pro 会员自助充值，论文投稿冲刺与日常科研随时可用。</li>
          <li><strong>科研绘图高效搭档</strong>：在本画廊筛选出目标顶刊的 <code>Figure 1</code> 构图与 <code>Python / R</code> 实测 HEX 色卡后，可直接交由 ChatGPT Plus / Pro 生成高质量 <code>matplotlib</code> / <code>ggplot2</code> / TikZ 代码并润色英文图注。</li>
        </ul>
        <a href="https://xqai.top">立即访问 XQAI 自助充值中心 ↗</a>
      </details>
    </td>
    <td width="50%" valign="top">
      <a href="#-支持作者"><strong>💖 虚位以待 · 成为赞助伙伴</strong></a><br><br>
      <sub>欢迎科研 AI 工具、云计算、API 平台及学术社区联系赞助或资源支持，共同维持开源顶刊图库持续免费开放。</sub><br><br>
      <sub>👉 <a href="#-支持作者">请作者喝杯咖啡 ☕</a> · <a href="https://daydayup-xq.github.io/cns-paper-figure-gallery/support.html">支持与赞助页面 ↗</a></sub>
    </td>
  </tr>
</table>

<sub>赞助伙伴介绍由合作方提供，服务详情、价格与可用性以伙伴官网实时页面为准。</sub>

---

**CNS 顶刊论文主图灵感画廊**持续月更收录 **Cell、Nature、Science 三大正刊及 65 本高影响力学科专刊** 近年发表论文的 **论文主图（`Figure 1` / `GA`）与正刊及核心大子刊实验结果大图（`Fig. 2–4`）**（最新总量与各期刊分布见上方徽章与 [📊 收录规模](#-收录规模)）。它是面向科研人员的构图与配色灵感索引，而不是论文评价排行。每张卡片直连原文 DOI / PMC，并自动标注出版体系、期刊级别、学科方向、整版视觉范式与实测 5 色色卡。

- **双板块 + 秒开增量架构**：顶部一键切换 **`📐 论文主图 (Fig. 1 / GA)`** 与 **`📊 实验结果图 (Fig. 2–6)`**；前端通过超轻量首屏启动包（`boot.js`）与按需懒加载索引包（`hero-index.js` / `results-index.js`）实现毫秒级首屏渲染与零卡顿多维筛选。
- **顶部一键筛选 & 按色系发现**：集成 `全部 · Cell · Nature · Science · ★正刊` 快捷点击胶囊、热门主题、**6 大色系圆点直筛**、68 本期刊下拉筛选、**🎲 随机灵感**洗牌发现与已选条件面包屑。
- **全景多视图展示**：自由切换 **`瀑布流`**、**`等高`** 与高密度 **`紧凑图墙`** 三种视图，默认按 **正刊优先 + 最新日期** 排序，也支持按高引用、标题与随机排序。
- **无遮挡期刊化卡片 & 个人参考图板**：卡片顶部以彩色边栏区分体系并支持点击 **`☆` 收藏进个人参考图板**（支持一键生成 `?saved=...` 分享链接与 AI 参考打包）；底部提供连续 5 色实测色条与一键复制 `Py` 列表。
- **灯箱同篇论文串看 & AI 复刻 Prompt**：点击进入 1:1 高清放大与官方高分辨率原图（`highres`），可在同一灯箱内直接横向切换 **本篇论文的 Fig. 1 / Fig. 2 / Fig. 3 / Fig. 4**，并一键导出可直接运行的 **Python (`matplotlib/seaborn`) / R (`ggplot2`) / CSS** 代码、`🤖 AI 复刻 Prompt` 与 `BibTeX`。
- **发网址即搜：AI 原生快搜索引**：内置 `llms.txt` 自动发现引导、`manifest.json`、1 跳分面/主题分片（`<100 KB`）、2 跳全库倒排索引与 `agent.html?q=...&format=json` 搜索页，直接把网站链接丢给 AI 即可快速命中顶刊对标图与实测配色。
- **官方 CDN 直链收录**：*Nature* 正刊全量收录近年研究论文主图与结果图，其余三大期刊与子刊按 Open Access 协议收录；所有图片均直接引用 Elsevier、Springer Nature 与 NCBI PMC Open Data (`pmc-oa-opendata`) 官方图床，保留完整 DOI 与来源归属。

---

## 📊 收录规模

<!-- AUTO:SCALE:START -->
当前全库共收录 **8,770 张论文主图（Fig. 1 / GA）** 与 **5,078 张正刊与核心大子刊实验结果大图（Fig. 2–4）**，涵盖 2024–2026 年（*Nature* 正刊全量 + 其余期刊 Open Access），覆盖配置中的全部 **68 本** CNS 正刊与子刊（数据更新于 `2027-01-01`）：

| 出版体系 | 2024 | 2025 | 2026 | 主图合计 | ★ 三大正刊 | 核心专刊大子刊 | 综合 / 小子刊 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 🟢 **Cell Press** | 389 | 554 | 1,326 | **2,269** | 976 | 1,263（21 本） | 30（*iScience* / *Cell Rep*） |
| 🔴 **Nature Portfolio** | 1,185 | 1,745 | 2,749 | **5,679** | 3,713 | 1,936（36 本） | 30（*Nat Commun*） |
| 🔵 **Science Family** | 277 | 294 | 251 | **822** | 153 | 77（4 本） | 592（*Sci Adv*） |
| **总计** | **1,851** | **2,593** | **4,326** | **8,770** | **4,842** | **3,276** | **652** |

### 实验结果图（Fig. 2–4 正刊与核心大子刊）

收录正刊 **2,653 张** + 核心专刊大子刊 **2,425 张**，覆盖 **64 本** CNS 正刊与核心大子刊：

| 结果图视觉范式 | 🟢 Cell | 🔴 Nature | 🔵 Science | 合计 | 直达浏览 |
|---|---:|---:|---:|---:|---|
| 📈 **定量统计与性能评测** (`quantitative-benchmark`) | 583 | 927 | 213 | **1,723** | [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=quantitative-benchmark) |
| 🧬 **高维组学与矩阵网络** (`omics-matrix`) | 371 | 349 | 133 | **853** | [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=omics-matrix) |
| 🔬 **显微成像与材料表征** (`imaging-characterization`) | 450 | 649 | 171 | **1,270** | [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=imaging-characterization) |
| 🧊 **三维结构与分子构象** (`structural-molecular`) | 78 | 142 | 75 | **295** | [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=structural-molecular) |
| 🗺️ **空间图谱与时空演化** (`spatial-system`) | 103 | 351 | 23 | **477** | [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=spatial-system) |
| ⚙️ **机制验证与理论模型** (`mechanism-validation`) | 201 | 193 | 66 | **460** | [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results&pattern=mechanism-validation) |
| **总计** | **1,786** | **2,611** | **681** | **5,078** | [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?section=results) |

### 按学科方向划分

| 学科方向 | 数量 | 占比 | 核心覆盖方向与示例链接 |
|---|---:|---:|---|
| 🧬 **生命科学与医学** (`bio-med`) | **5,014** | 57.2% | 结构生物、免疫肿瘤、神经科学、单细胞、临床医学 · [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=bio-med) |
| ⚛️ **物理、光学与工程** (`phys-eng`) | **1,198** | 13.7% | 量子信息、光子学、柔性电子、机器人、天体物理 · [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=phys-eng) |
| 🧪 **材料与化学纳米** (`mat-chem`) | **854** | 9.7% | 有机/无机合成、纳米催化、MOF/COF、高分子与器件化学 · [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=mat-chem) |
| ⚡ **能源、地球与环境** (`energy-env`) | **837** | 9.5% | 二次电池、光伏催化、气候变化、水资源与可持续发展 · [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=energy-env) |
| 🤖 **AI 与计算科学** (`ai-comp`) | **556** | 6.3% | 科学基础模型、AI4Science、生物信息算法、计算神经 · [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=ai-comp) |
| 🌐 **交叉与行为社会** (`inter-soc`) | **311** | 3.5% | 人类行为、心理学、心理健康、城市系统与交叉学科 · [浏览 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?discipline=inter-soc) |

<details>
<summary>📚 <strong>展开查看全部 68 本已收录期刊明细</strong></summary>

- **🟢 Cell 系列（24 本 · 2,269 张）**：*Cell* (976) · *Patterns* (114) · *Cancer Cell* (91) · *Cell Reports Medicine* (87) · *Cell Systems* (76) · *Molecular Cell* (76) · *Immunity* (75) · *Cell Genomics* (74) · *Neuron* (73) · *Current Biology* (71) · *Cell Chemical Biology* (68) · *Cell Stem Cell* (67) · *Med* (65) · *Cell Host & Microbe* (64) · *Developmental Cell* (61) · *Cell Metabolism* (52) · *Structure* (43) · *Chem* (35) · *Device* (29) · *iScience* (28) · *Joule* (21) · *Matter* (11) · *One Earth* (10) · *Cell Reports* (2)
- **🔴 Nature 系列（38 本 · 5,679 张）**：*Nature* (3,713) · *Nature Methods* (139) · *Nature Medicine* (115) · *Nature Physics* (104) · *Nature Human Behaviour* (92) · *Nature Machine Intelligence* (81) · *Nature Chemistry* (73) · *Nature Aging* (64) · *Nature Genetics* (61) · *Nature Mental Health* (61) · *Nature Structural & Molecular Biology* (60) · *Nature Astronomy* (59) · *Nature Ecology & Evolution* (59) · *Nature Photonics* (58) · *Nature Chemical Biology* (57) · *Nature Geoscience* (57) · *Nature Materials* (51) · *Nature Climate Change* (50) · *Nature Microbiology* (50) · *Nature Nanotechnology* (50) · *Nature Plants* (47) · *Nature Cities* (41) · *Nature Computational Science* (39) · *Nature Neuroscience* (39) · *Nature Sustainability* (39) · *Nature Energy* (38) · *Nature Cancer* (36) · *Nature Cardiovascular Research* (36) · *Nature Cell Biology* (36) · *Nature Electronics* (36) · *Nature Catalysis* (35) · *Nature Synthesis* (35) · *Nature Biotechnology* (32) · *Nature Communications* (30) · *Nature Food* (30) · *Nature Immunology* (30) · *Nature Water* (26) · *Nature Biomedical Engineering* (20)
- **🔵 Science 系列（6 本 · 822 张）**：*Science Advances* (592) · *Science* (153) · *Science Translational Medicine* (36) · *Science Immunology* (32) · *Science Signaling* (8) · *Science Robotics* (1)

</details>
<!-- AUTO:SCALE:END -->

---

## 🧭 视觉模式

标签描述图的视觉表达功能，帮助按构图形式而不是仅按关键词找参考：

<!-- AUTO:PATTERNS:START -->
| 标签 | 数量 | 含义与构图参考场景 | 直达筛选 |
|---|---:|---|---|
| 🎯 `graphical-abstract` | **563** | 单图视觉摘要（GA），用一眼看懂的概览凝练研究核心发现（含 Cell 系 `fx1` 摘要图） | [筛选 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=graphical-abstract) |
| 🔬 `mechanism` | **1,697** | 分子结合机制、催化循环、细胞或神经信号通路示意图 | [筛选 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=mechanism) |
| 📐 `pipeline` | **1,060** | 端到端实验路线、系统架构、AI 模型流程或研究框架图 | [筛选 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=pipeline) |
| 📊 `multipanel` | **4,413** | 典型顶刊 `Fig. 1` 发现总览：概念引出与核心实验曲线/表征并排组合 | [筛选 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=multipanel) |
| 🗺️ `characterization` | **1,037** | 冷冻电镜分子结构、空间转录组全景图谱、材料表征及地理分布 | [筛选 ↗](https://daydayup-xq.github.io/cns-paper-figure-gallery/?pattern=characterization) |
<!-- AUTO:PATTERNS:END -->

---

## 🎨 实测色卡提取

每张卡片底部直接展示 5 色实测调色板与 `Py` 一键复制按钮（已核对条目优先展示精选色系与 `Agent JSON ↗` 入口）；点击右上角 **「✨ 精选色系 · Agent」** 可总览所有经高清原图视觉与像素核对的 CNS 正刊精选色板与版式骨架，并支持一键复制 Agent 接入提示词、接口 URL 与 Python / R / CSS 代码片段；在 **Lightbox 大图弹窗** 内同样支持直接导出：

```python
# 在卡片点击 "Py" 或 Lightbox 点击 "Python" 后直接用于 matplotlib / seaborn
import seaborn as sns
palette = ["#2b5c8f", "#c84b31", "#2e8b57", "#d98c26", "#724e98"]
sns.set_palette(palette)
```

```r
# Lightbox 点击 "R" 后直接用于 ggplot2
library(ggplot2)
palette <- c("#2b5c8f", "#c84b31", "#2e8b57", "#d98c26", "#724e98")
scale_color_manual(values = palette)
```

---

## 🤖 Agent 静态接口（Beta）

为方便用户直接把网站链接丢给 ChatGPT / Claude / Codex / 科研绘图 Agent，或让脚本工作流在零后端、零鉴权、CORS 友好的条件下高速检索全库主图与实验结果大图，站点同时提供 **`llms.txt` 自动发现引导**、**全库静态分片快搜索引（`schema_version: "1.1"`）**、**可交互 JSON 搜索页（`agent.html`）** 与 **已核对正刊精选色板接口（`schema_version: "1.0"`）**：

| 接口路径 | 用途说明 | 在线访问示例 |
|---|---|---|
| `llms.txt` | **AI 首读导航**：1 跳/2 跳检索协议、合法枚举 ID、Top 30 主题直链与 10 行 Python 查询代码 | [`llms.txt`](https://daydayup-xq.github.io/cns-paper-figure-gallery/llms.txt) |
| `api/v1/manifest.json` | 机器可读总清单（实时总量、枚举、分面 URL 模板与分片统计，`schema_version: "1.1"`） | [`manifest.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/manifest.json) |
| `api/v1/search/facets/*.json` | **1 跳分面榜**：按 `section × (discipline / pattern / color / family)` 与交叉组合预排序（每片 `<100 KB`） | [`hero-disc-ai-comp-pat-pipeline.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/search/facets/hero-disc-ai-comp-pat-pipeline.json) |
| `api/v1/search/topics.json` & `topics/{slug}.json` | **1 跳热门主题/图表元素分片**（如 `umap`、`crispr`、`perovskite`、`cryo-em`，主图+结果图均衡 Top 50） | [`topics.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/search/topics.json) |
| `api/v1/search/terms/{xx}.json` & `docs/{cc}.json` | **2 跳全库倒排索引**：任意关键词先查 2 字符前缀分片取 Top 24 文档 ID，再按 `doc // 200` 拉取对应文档块 | [`fe.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/search/terms/fe.json) |
| `agent.html?q=...&format=json` | **浏览器 / JS Agent 快搜页**：支持 `q` / `section` / `discipline` / `pattern` / `color` / `tier` / `limit` / `format=json` | [`agent.html?q=umap&section=results&limit=5`](https://daydayup-xq.github.io/cns-paper-figure-gallery/agent.html?q=umap&section=results&limit=5) |
| `api/v1/index.json` | 精选轻量清单（v1.0 向后兼容，仅已核对正刊色系） | [`index.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/index.json) |
| `api/v1/curated.json` | 全量精选合集（一次性返回全部已核对条目完整字段，适合批量上下文注入） | [`curated.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/curated.json) |
| `api/v1/items/{id}.json` | 单图详情接口（含论文元数据、高清原图直链、语义分角色色板与中文版式说明） | [`nature-2025-pmc11711098.json`](https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/items/nature-2025-pmc11711098.json) |

### 本地 / 远程命令行快搜（零依赖）

```bash
# 本地读取 api/v1/search/（加 --remote 直接走 GitHub Pages HTTPS）
python -X utf8 scripts/search_figures.py --section hero --discipline ai-comp --pattern pipeline --limit 5
python -X utf8 scripts/search_figures.py --q "umap" --section results --limit 5 --json
python -X utf8 scripts/search_figures.py --q "ferroelectric" --limit 5 --remote
```

### 单图接口字段结构示例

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

- **双层色系兼容**：未核对条目保留原有 `palette` 自动提取色系；已通过视觉核对的条目在 `data/figures.json` 中新增 `palette_curated`（`status: "verified"`），画廊卡片自动优先展示精选角色色块并附带 `✨ 精选色系` 与 `Agent JSON ↗` 入口。
- **确定性同步构建**：新增或修改 `palette_curated` 后，运行以下命令即可同步更新 `api/v1/` 与前端轻量打包索引（`boot.js` / `hero-index.js` / `results-index.js`）：

```bash
python -X utf8 scripts/build_agent_api.py
python -X utf8 scripts/build_agent_search.py
python -X utf8 scripts/validate_gallery.py
```

---

## 🚀 快速开始

在线浏览：**[GitHub Pages 在线画廊](https://daydayup-xq.github.io/cns-paper-figure-gallery/)**

本地运行或复现采集：

```bash
git clone https://github.com/daydayup-xq/cns-paper-figure-gallery.git
cd cns-paper-figure-gallery

# 方式一：本地 HTTP 服务预览（或直接双击打开 index.html）
python -m http.server 8080

# 方式二：增量采集主图与正刊及核心大子刊结果大图（需 requests、pillow）
python -X utf8 scripts/crawl_cns_figures.py --merge --max-new 500 --workers 32
python -X utf8 scripts/crawl_result_figures.py --merge --tiers flagship subjournal --max-new 300 --workers 24
python -X utf8 scripts/build_frontend_bundles.py
python -X utf8 scripts/build_agent_search.py
python -X utf8 scripts/sync_readme_stats.py
python -X utf8 scripts/validate_gallery.py
```

- **每月自动更新**：仓库内置 [`.github/workflows/update-figures.yml`](.github/workflows/update-figures.yml) 与 [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml)，每月 1 日 03:00 UTC（北京时间 11:00）自动增量采集最新 CNS 主图（最多 500 篇）与正刊及核心大子刊结果大图（最多 300 张），同步重建前端秒开数据包、更新 `README.md` / `README.en.md` 统计数据并发布新版 **GitHub Pages**。

## 🗃️ 仓库结构

```text
├── index.html                  # 画廊主页（双板块切换 / 按色系筛选 / 同文串看灯箱 / 个人参考图板）
├── agent.html                  # Agent 可交互 / ?format=json 全库快速搜索页
├── llms.txt                    # AI / LLM 自动发现导航说明书（1 跳/2 跳检索协议与枚举）
├── support.html                # 独立赞赏支持与赞助伙伴页面（中英双语）
├── README.md / README.en.md    # 中英文项目文档（动态统计区块自动同步）
├── api/v1/
│   ├── manifest.json           # Agent 快搜总清单（schema 1.1，总量/枚举/分片模板）
│   ├── index.json              # Agent 轻量精选索引清单（v1.0）
│   ├── curated.json            # Agent 全量精选数据包（v1.0）
│   ├── items/{id}.json         # 单图完整元数据、角色色板与版式参考接口
│   └── search/
│       ├── facets/*.json       # 1 跳分面与交叉分面预排序排行榜
│       ├── topics.json         # 1 跳热门科研主题与图表元素索引
│       ├── topics/{slug}.json  # 均衡主图+结果图主题分片（Top 50）
│       ├── terms/{xx}.json     # 2 字符前缀倒排索引分片（Top 24 doc ID）
│       └── docs/{cc}.json      # 紧凑文档分块存储（200 docs/块）
├── assets/
│   ├── style.css / app.js      # 样式与高速事件委托交互引擎（content-visibility 优化）
│   ├── i18n.js                 # 中英文切换词典
│   ├── boot.js                 # 超轻量首屏启动包（全局计数 + 首屏卡片 + 精选色系）
│   ├── hero-index.js           # 论文主图紧凑元组索引包（异步加载）
│   ├── results-index.js        # 实验结果图紧凑元组索引包（按需懒加载）
│   ├── logo.png / favicon.png  # 网站品牌 Logo 与浏览器图标
│   └── wechat-pay.jpg          # 作者赞赏收款码
├── data/
│   ├── journals.json           # 68 本 CNS 期刊、视觉范式与色系映射配置
│   ├── figures.json            # 全量论文主图权威清单（含可选 palette_curated）
│   └── result_figures.json     # 正刊与核心大子刊实验结果大图权威清单（Fig. 2–4）
├── docs/                       # 项目横幅与赞助伙伴视觉资产
├── scripts/
│   ├── crawl_cns_figures.py    # OpenAlex + NCBI E-Utilities + 官方 CDN 主图采集管线
│   ├── crawl_result_figures.py # 正刊与大子刊 Fig. 2–4 实验结果图与 JATS XML 图注采集管线
│   ├── build_agent_api.py      # 从 palette_curated 生成 /api/v1/（v1.0）
│   ├── build_agent_search.py   # 构建 /api/v1/search/ 分片、manifest.json 与 llms.txt
│   ├── search_figures.py       # 零依赖本地 / HTTPS (--remote) Agent 快搜 CLI
│   ├── build_frontend_bundles.py # 生成 boot.js + hero-index.js + results-index.js 与 6-bit 色系掩码
│   ├── sync_readme_stats.py    # 从 data/*.json 自动同步中英文 README 徽章与统计表
│   └── validate_gallery.py     # 主图/结果图完整性、Agent API、包校验与 README 同步校验
└── .github/workflows/          # Pages 部署与每月定时增量更新工作流
```

## ⚠️ 版权

论文元数据来自 [OpenAlex](https://openalex.org/) 与 [NCBI E-Utilities](https://www.ncbi.nlm.nih.gov/books/NBK25500/)，所有图像均不保存在本仓库，而是直接外链自 Elsevier (`ars.els-cdn.com`)、Springer Nature (`media.springernature.com`) 与 AWS Open Data `pmc-oa-opendata` (`pmc-oa-opendata.s3.amazonaws.com`)。图片版权归原作者及各自出版方所有，仅作非商业科研学习与版式参考索引：其中 Open Access 期刊遵循原论文对应的 CC BY / OA 协议，*Nature* 正刊非 OA 条目直链官方页面公开主图预览并保留完整原论文 DOI；本站前端与工具代码采用 [MIT License](LICENSE) 开源。

## 📌 引用

```bibtex
@misc{cns_paper_figure_gallery,
  title  = {CNS Paper Figure Gallery: An All-Discipline Gallery of Figure 1 and Graphical Abstracts from Cell, Nature, and Science},
  year   = {2026},
  url    = {https://github.com/daydayup-xq/cns-paper-figure-gallery}
}
```

<details>
<summary><strong>🖼️ 精选图录（Cell · Nature · Science 示例）</strong></summary>

浏览完整实时收录图库请访问 [在线画廊](https://daydayup-xq.github.io/cns-paper-figure-gallery/)。以下图片均直链自出版商或 PMC 官方图床，点击标题可跳转原论文：

| <a href="https://doi.org/10.1016/j.cell.2026.01.026"><img src="https://ars.els-cdn.com/content/image/1-s2.0-S0092867426001133-gr1.jpg" width="230"></a><br><sub><strong>Cell</strong> (2026) · <a href="https://doi.org/10.1016/j.cell.2026.01.026">PLANeT: Understanding and leveraging the genome of land plants for a sustainable future</a></sub> | <a href="https://doi.org/10.1038/s41586-025-09064-1"><img src="https://media.springernature.com/lw685/springer-static/image/art%3A10.1038%2Fs41586-025-09064-1/MediaObjects/41586_2025_9064_Fig1_HTML.png" width="230"></a><br><sub><strong>Nature</strong> (2026) · <a href="https://doi.org/10.1038/s41586-025-09064-1">Tracing the spread of Germanic languages using ancient genomics</a></sub> | <a href="https://doi.org/10.1126/science.adx4174"><img src="https://pmc-oa-opendata.s3.amazonaws.com/PMC12850507.1/nihms-2134378-f0001.jpg" width="230"></a><br><sub><strong>Science</strong> (2026) · <a href="https://doi.org/10.1126/science.adx4174">Inherited resilience to clonal hematopoiesis by modifying stem cell RNA regulation</a></sub> |
|---|---|---|
| <a href="https://doi.org/10.1016/j.ccell.2026.05.008"><img src="https://ars.els-cdn.com/content/image/1-s2.0-S1535610826002539-gr1.jpg" width="230"></a><br><sub><strong>Cancer Cell</strong> (2026) · <a href="https://doi.org/10.1016/j.ccell.2026.05.008">Pathogenesis of diffuse large B cell lymphoma proteogenotypes</a></sub> | <a href="https://doi.org/10.1038/s43587-026-01125-y"><img src="https://media.springernature.com/lw685/springer-static/image/art%3A10.1038%2Fs43587-026-01125-y/MediaObjects/43587_2026_1125_Fig1_HTML.png" width="230"></a><br><sub><strong>Nature Aging</strong> (2026) · <a href="https://doi.org/10.1038/s43587-026-01125-y">A unifying model of stem cell dynamics explains age-related methylation patterns across mammals</a></sub> | <a href="https://doi.org/10.1126/sciimmunol.ads9407"><img src="https://pmc-oa-opendata.s3.amazonaws.com/PMC12922763.1/nihms-2138343-f0001.jpg" width="230"></a><br><sub><strong>Science Immunology</strong> (2026) · <a href="https://doi.org/10.1126/sciimmunol.ads9407">The OAS–RNase L pathway: Insights from experiments of nature</a></sub> |

</details>

## 📺 视频教程与社区

- **抖音月度顶刊配图拆解与 AI 绘图实战**：关注作者抖音 **[晓庆在学习（读博版）↗](https://www.douyin.com/user/MS4wLjABAAAAJ1JAmqyZ45QsjJGThwosaf_tHrKzCD_ygkWyB-0I1no)**
- **姊妹开源套件（MIT）**：**[CNS Skills (`daydayup-xq/cns-skills`) ↗](https://github.com/daydayup-xq/cns-skills)** · **[在线官网 ↗](https://daydayup-xq.github.io/cns-skills/)** — 配合本画廊一键画出 CNS 投稿级 Fig. 1 与实验结果大图。
- **推荐新期刊 / 提交色板反馈**：欢迎提交 [GitHub Issue](https://github.com/daydayup-xq/cns-paper-figure-gallery/issues) 推荐想补充的顶刊或视觉范式。

<!-- 如需展示抖音号 / 交流群二维码，将图片放到 docs/douyin-qr.png 与 docs/wechat-group-qr.png 后取消下方注释：
<table>
  <tr>
    <td align="center"><b>抖音顶刊拆解</b><br><img src="docs/douyin-qr.png" width="200" alt="抖音二维码"></td>
    <td align="center"><b>科研绘图交流群</b><br><img src="docs/wechat-group-qr.png" width="200" alt="交流群二维码"></td>
  </tr>
</table>
-->

## ♡ 支持作者

### 请作者喝杯咖啡 ☕

如果这个画廊帮你找到了顶刊论文配图与配色灵感，欢迎随意支持，帮助我持续整理主图、更新数据和维护工具。

<table>
  <tr>
    <td align="center" valign="top"><strong>微信支付</strong><br><a href="assets/wechat-pay.jpg"><img src="assets/wechat-pay.jpg" alt="微信收款码，点击查看原图" width="220"></a></td>
    <td align="center" valign="top"><strong>赞助伙伴 · XQAI</strong><br><a href="https://xqai.top"><img src="docs/xqai-banner.svg" alt="XQAI AI 会员自助充值中心" width="320"></a><br><br><sub>ChatGPT Plus / Pro 24h 全自动自助充值：<a href="https://xqai.top"><strong>https://xqai.top ↗</strong></a></sub></td>
  </tr>
</table>

<sub>点击微信收款码可查看原图；手机浏览可保存图片，在微信扫一扫中从相册选择。也可访问网页端 <a href="https://daydayup-xq.github.io/cns-paper-figure-gallery/support.html">支持页面 ↗</a>。</sub>

打赏完全自愿，金额随意。感谢你的支持，点个 **Star**、分享给同伴和提 Issue 反馈也同样重要。

## ⭐ Star History

<a href="https://www.star-history.com/#daydayup-xq/cns-paper-figure-gallery&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=daydayup-xq/cns-paper-figure-gallery&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=daydayup-xq/cns-paper-figure-gallery&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=daydayup-xq/cns-paper-figure-gallery&type=Date" />
 </picture>
</a>

## 🙏 致谢

- 灵感致谢：本项目在立项设计、开源展示形式与部分使用引导思路上，深受开源项目 [Top-Conf Figure Gallery (`qwdwqfwq/topconf-paper-figure-gallery`)](https://github.com/qwdwqfwq/topconf-paper-figure-gallery) 启发，在此向原作者表达诚挚感谢。
- 数据与开放获取支持：感谢 [OpenAlex](https://openalex.org/) 提供开放文献检索接口，以及 [NCBI E-Utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) 与 [PubMed Central Open Access Subset](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) 提供的开放获取论文与配图数据支持。
- 技术与设计参考：感谢所有为科研绘图、数据可视化与开源社区贡献工具与灵感的开发者与科研作者。

