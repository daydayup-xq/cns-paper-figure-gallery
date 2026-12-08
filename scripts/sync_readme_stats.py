#!/usr/bin/env python3
"""Synchronize dynamic dataset statistics in README.md and README.en.md."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any
from urllib.parse import quote

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
FIGURES_PATH = DATA_DIR / "figures.json"
RESULT_FIGURES_PATH = DATA_DIR / "result_figures.json"
JOURNALS_PATH = DATA_DIR / "journals.json"
BASE_URL = "https://daydayup-xq.github.io/cns-paper-figure-gallery"

FAMILY_META: list[dict[str, str]] = [
    {"id": "cell", "emoji": "🟢", "label_zh": "Cell Press", "label_en": "Cell Press", "series_zh": "Cell 系列", "series_en": "Cell Press"},
    {"id": "nature", "emoji": "🔴", "label_zh": "Nature Portfolio", "label_en": "Nature Portfolio", "series_zh": "Nature 系列", "series_en": "Nature Portfolio"},
    {"id": "science", "emoji": "🔵", "label_zh": "Science Family", "label_en": "Science Family", "series_zh": "Science 系列", "series_en": "Science Family"},
]

DISCIPLINE_META: dict[str, dict[str, str]] = {
    "bio-med": {
        "icon": "🧬",
        "name_zh": "生命科学与医学",
        "name_en": "Life Sciences & Biomedical",
        "desc_zh": "结构生物、免疫肿瘤、神经科学、单细胞、临床医学",
        "desc_en": "Structural biology, immunology, oncology, neuroscience, clinical & single-cell studies",
    },
    "phys-eng": {
        "icon": "⚛️",
        "name_zh": "物理、光学与工程",
        "name_en": "Physics, Optics & Engineering",
        "desc_zh": "量子信息、光子学、柔性电子、机器人、天体物理",
        "desc_en": "Quantum computing, photonics, flexible electronics, robotics, astronomy",
    },
    "energy-env": {
        "icon": "⚡",
        "name_zh": "能源、地球与环境",
        "name_en": "Energy, Earth & Environment",
        "desc_zh": "二次电池、光伏催化、气候变化、水资源与可持续发展",
        "desc_en": "Batteries, photovoltaics, electrocatalysis, climate & sustainability",
    },
    "mat-chem": {
        "icon": "🧪",
        "name_zh": "材料与化学纳米",
        "name_en": "Materials, Chemistry & Nano",
        "desc_zh": "有机/无机合成、纳米催化、MOF/COF、高分子与器件化学",
        "desc_en": "Catalysis, synthesis, MOFs/COFs, polymers, nanoscience & device chemistry",
    },
    "ai-comp": {
        "icon": "🤖",
        "name_zh": "AI 与计算科学",
        "name_en": "AI & Computational Science",
        "desc_zh": "科学基础模型、AI4Science、生物信息算法、计算神经",
        "desc_en": "Foundation models, AI4Science, bioinformatics pipelines & scientific ML",
    },
    "inter-soc": {
        "icon": "🌐",
        "name_zh": "交叉与行为社会",
        "name_en": "Interdisciplinary & Society",
        "desc_zh": "人类行为、心理学、心理健康、城市系统与交叉学科",
        "desc_en": "Human behavior, mental health, urban systems & interdisciplinary science",
    },
}

HERO_PATTERN_META: list[dict[str, str]] = [
    {
        "id": "graphical-abstract",
        "icon": "🎯",
        "desc_zh": "单图视觉摘要（GA），用一眼看懂的概览凝练研究核心发现（含 Cell 系 `fx1` 摘要图）",
        "desc_en": "Single-panel visual overview summarizing key findings (including Cell Press `fx1` graphics)",
    },
    {
        "id": "mechanism",
        "icon": "🔬",
        "desc_zh": "分子结合机制、催化循环、细胞或神经信号通路示意图",
        "desc_en": "Molecular pathways, catalytic cycles, cellular or neural signaling schematics",
    },
    {
        "id": "pipeline",
        "icon": "📐",
        "desc_zh": "端到端实验路线、系统架构、AI 模型流程或研究框架图",
        "desc_en": "Experimental workflows, computational architectures, model training pipelines",
    },
    {
        "id": "multipanel",
        "icon": "📊",
        "desc_zh": "典型顶刊 `Fig. 1` 发现总览：概念引出与核心实验曲线/表征并排组合",
        "desc_en": "Classic composite Figure 1 discovery overview blending conceptual hooks & key data plots",
    },
    {
        "id": "characterization",
        "icon": "🗺️",
        "desc_zh": "冷冻电镜分子结构、空间转录组全景图谱、材料表征及地理分布",
        "desc_en": "Cryo-EM structures, spatial transcriptomics atlases, microscopy & global maps",
    },
]

RESULT_PATTERN_META: list[dict[str, str]] = [
    {
        "id": "quantitative-benchmark",
        "icon": "📈",
        "name_zh": "定量统计与性能评测",
        "name_en": "Quantitative & Benchmark",
    },
    {
        "id": "omics-matrix",
        "icon": "🧬",
        "name_zh": "高维组学与矩阵网络",
        "name_en": "Omics, Matrix & Network",
    },
    {
        "id": "imaging-characterization",
        "icon": "🔬",
        "name_zh": "显微成像与材料表征",
        "name_en": "Imaging & Characterization",
    },
    {
        "id": "structural-molecular",
        "icon": "🧊",
        "name_zh": "三维结构与分子构象",
        "name_en": "3D Structure & Conformation",
    },
    {
        "id": "spatial-system",
        "icon": "🗺️",
        "name_zh": "空间图谱与时空演化",
        "name_en": "Spatial & Spatiotemporal",
    },
    {
        "id": "mechanism-validation",
        "icon": "⚙️",
        "name_zh": "机制验证与理论模型",
        "name_en": "Mechanism & Theory Validation",
    },
]


def parse_updated_date(meta: dict[str, Any]) -> str:
    raw = str(meta.get("updated_at") or "").strip()
    if len(raw) >= 10 and raw[4:5] == "-" and raw[7:8] == "-":
        return raw[:10]
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def compute_stats(
    figures_payload: dict[str, Any],
    result_payload: dict[str, Any],
    journals_cfg: dict[str, Any],
) -> dict[str, Any]:
    figures = figures_payload.get("figures", [])
    total = len(figures)
    if total == 0:
        raise ValueError("data/figures.json contains 0 figures")

    updated_date = parse_updated_date(figures_payload.get("meta") or {})
    res_updated = parse_updated_date(result_payload.get("meta") or {})
    if res_updated > updated_date:
        updated_date = res_updated
    years = sorted({int(fig["year"]) for fig in figures})

    tier_counts: Counter[str] = Counter()
    year_totals: Counter[int] = Counter()
    disc_counts: Counter[str] = Counter()
    pat_counts: Counter[str] = Counter()
    family_totals: Counter[str] = Counter()
    family_year_counts: dict[str, Counter[int]] = defaultdict(Counter)
    family_tier_counts: dict[str, Counter[str]] = defaultdict(Counter)
    journal_counts: Counter[str] = Counter()
    family_sub_slugs: dict[str, set[str]] = defaultdict(set)
    family_oa_slugs: dict[str, set[str]] = defaultdict(set)
    curated_count = 0

    for fig in figures:
        fam = str(fig["family"])
        tier = str(fig["tier"])
        yr = int(fig["year"])
        slug = str(fig["journal_slug"])
        disc = str(fig["discipline"])
        pat = str(fig["pattern"])

        family_totals[fam] += 1
        tier_counts[tier] += 1
        year_totals[yr] += 1
        disc_counts[disc] += 1
        pat_counts[pat] += 1
        family_year_counts[fam][yr] += 1
        family_tier_counts[fam][tier] += 1
        journal_counts[slug] += 1

        if tier == "subjournal":
            family_sub_slugs[fam].add(slug)
        elif tier == "oa-series":
            family_oa_slugs[fam].add(slug)

        pc = fig.get("palette_curated")
        if isinstance(pc, dict) and pc.get("status") == "verified":
            curated_count += 1

    journals_by_slug = {j["slug"]: j for j in journals_cfg.get("journals", [])}
    configured_journals = len(journals_cfg.get("journals", []))
    covered_journals = len(journal_counts)

    family_journals: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for slug, count in journal_counts.items():
        if count <= 0:
            continue
        jmeta = journals_by_slug.get(slug)
        if jmeta:
            fam = jmeta["family"]
            title = jmeta["title"]
            short = jmeta.get("short") or title
        else:
            sample = next(f for f in figures if f["journal_slug"] == slug)
            fam = sample["family"]
            title = sample["journal"]
            short = title
        family_journals[fam].append({"slug": slug, "title": title, "short": short, "count": count})

    for fam in family_journals:
        family_journals[fam].sort(key=lambda item: (-item["count"], item["title"]))

    oa_shorts: dict[str, list[str]] = {}
    for fam_info in FAMILY_META:
        fam_id = fam_info["id"]
        oa_items = []
        for slug in family_oa_slugs.get(fam_id, set()):
            jmeta = journals_by_slug.get(slug)
            title = jmeta["title"] if jmeta else slug
            short = (jmeta.get("short") or title) if jmeta else title
            oa_items.append((journal_counts[slug], title, short))
        oa_items.sort(key=lambda item: (-item[0], item[1]))
        oa_shorts[fam_id] = [f"*{short}*" for _, _, short in oa_items]

    cfg_disc_map = {d["id"]: d for d in journals_cfg.get("disciplines", [])}
    disc_rows: list[dict[str, Any]] = []
    for disc_id, count in sorted(disc_counts.items(), key=lambda kv: (-kv[1], kv[0])):
        meta = DISCIPLINE_META.get(disc_id)
        if meta is None:
            cfg = cfg_disc_map.get(disc_id, {})
            meta = {
                "icon": cfg.get("icon", "📌"),
                "name_zh": cfg.get("name_zh", disc_id),
                "name_en": cfg.get("name", disc_id),
                "desc_zh": cfg.get("name_zh", disc_id),
                "desc_en": cfg.get("name", disc_id),
            }
        disc_rows.append(
            {
                "id": disc_id,
                "count": count,
                "pct": f"{count / total * 100:.1f}%",
                **meta,
            }
        )

    pat_rows: list[dict[str, Any]] = [{"count": pat_counts[p["id"]], **p} for p in HERO_PATTERN_META]

    # Compute Result Figures stats
    res_figs = result_payload.get("figures", [])
    res_total = len(res_figs)
    res_family_totals: Counter[str] = Counter()
    res_tier_counts: Counter[str] = Counter()
    res_journals: set[str] = set()
    res_pat_family_counts: dict[str, Counter[str]] = defaultdict(Counter)
    res_pat_totals: Counter[str] = Counter()
    for rf in res_figs:
        fam = str(rf["family"])
        rpat = str(rf["pattern"])
        res_family_totals[fam] += 1
        res_tier_counts[str(rf.get("tier") or "")] += 1
        res_journals.add(str(rf.get("journal_slug") or ""))
        res_pat_totals[rpat] += 1
        res_pat_family_counts[rpat][fam] += 1

    res_pat_rows: list[dict[str, Any]] = []
    for rp in RESULT_PATTERN_META:
        pid = rp["id"]
        res_pat_rows.append(
            {
                **rp,
                "cell": res_pat_family_counts[pid]["cell"],
                "nature": res_pat_family_counts[pid]["nature"],
                "science": res_pat_family_counts[pid]["science"],
                "total": res_pat_totals[pid],
            }
        )

    return {
        "total": total,
        "res_total": res_total,
        "updated_date": updated_date,
        "years": years,
        "tier_counts": tier_counts,
        "year_totals": year_totals,
        "curated_count": curated_count,
        "configured_journals": configured_journals,
        "covered_journals": covered_journals,
        "family_totals": family_totals,
        "family_year_counts": family_year_counts,
        "family_tier_counts": family_tier_counts,
        "family_sub_counts": {k: len(v) for k, v in family_sub_slugs.items()},
        "oa_shorts": oa_shorts,
        "family_journals": family_journals,
        "disc_rows": disc_rows,
        "pat_rows": pat_rows,
        "res_family_totals": res_family_totals,
        "res_tier_counts": res_tier_counts,
        "res_covered_journals": len(res_journals),
        "res_pat_rows": res_pat_rows,
    }


def render_badges(stats: dict[str, Any], lang: str) -> str:
    years = stats["years"]
    year_range = f"{years[0]}--{years[-1]}" if len(years) > 1 else str(years[0])
    tier = stats["tier_counts"]
    hero_badge = quote(f"{stats['total']:,}", safe="")
    res_badge = quote(f"{stats['res_total']:,}", safe="")
    curated_anchor = "#-agent-静态接口beta" if lang == "zh" else "#-static-agent-api-beta"
    lines = [
        f"![Hero Figures](https://img.shields.io/badge/hero%20figures-{hero_badge}-orange)",
        f"[![Result Figures](https://img.shields.io/badge/result%20plates-{res_badge}-blue)]({BASE_URL}/?section=results)",
        (
            "![Flagship·Subjournal·OA](https://img.shields.io/badge/"
            f"Flagship%C2%B7Sub%C2%B7OA-{tier['flagship']}%C2%B7{tier['subjournal']}%C2%B7{tier['oa-series']}-gold)"
        ),
        (
            f"[![Curated Palettes](https://img.shields.io/badge/"
            f"curated%20palettes-{stats['curated_count']}-teal)]({curated_anchor})"
        ),
        (
            "![Journals](https://img.shields.io/badge/"
            f"journals-Cell%C2%B7Nature%C2%B7Science%20({stats['covered_journals']})-purple)"
        ),
        f"![Years](https://img.shields.io/badge/years-{year_range}-success)",
    ]
    return "\n".join(lines)


def render_scale(stats: dict[str, Any], lang: str) -> str:
    years = stats["years"]
    year_span = f"{years[0]}–{years[-1]}" if len(years) > 1 else str(years[0])
    total = stats["total"]
    res_total = stats["res_total"]
    covered = stats["covered_journals"]
    configured = stats["configured_journals"]
    updated = stats["updated_date"]

    lines: list[str] = []
    if lang == "zh":
        cov_text = (
            f"覆盖配置中的全部 **{covered} 本** CNS 正刊与子刊"
            if covered == configured
            else f"覆盖 **{covered} / {configured} 本** 已配置 CNS 正刊与子刊"
        )
        lines.append(
            f"当前全库共收录 **{total:,} 张论文主图（Fig. 1 / GA）** 与 **{res_total:,} 张正刊与核心大子刊实验结果大图（Fig. 2–4）**，"
            f"涵盖 {year_span} 年（*Nature* 正刊全量 + 其余期刊 Open Access），{cov_text}（数据更新于 `{updated}`）："
        )
    else:
        cov_text = (
            f"covering all **{covered} / {configured}** curated CNS flagship and sub-journals"
            if covered == configured
            else f"covering **{covered} / {configured}** curated CNS flagship and sub-journals"
        )
        lines.append(
            f"Currently indexing **{total:,} Hero figures (Fig. 1 / GA)** and **{res_total:,} Flagship & Major Sub-journal Experimental Result plates (Fig. 2–4)** "
            f"from **{year_span}** (full *Nature* flagship coverage + Open Access across *Cell*, *Science*, and sub-journals), "
            f"{cov_text} (last updated `{updated}`):"
        )

    lines.append("")
    year_headers = " | ".join(str(yr) for yr in years)
    year_align = "|".join("---:" for _ in years)
    if lang == "zh":
        lines.append(f"| 出版体系 | {year_headers} | 主图合计 | ★ 三大正刊 | 核心专刊大子刊 | 综合 / 小子刊 |")
    else:
        lines.append(f"| Publisher Family | {year_headers} | Total Figures | ★ Flagships | Major Sub-journals | Broad OA Sub-journals |")
    lines.append(f"|---|{year_align}|---:|---:|---:|---:|")

    for fam in FAMILY_META:
        fid = fam["id"]
        label = fam["label_zh"] if lang == "zh" else fam["label_en"]
        yr_cells = " | ".join(f"{stats['family_year_counts'][fid][yr]:,}" for yr in years)
        fam_total = f"**{stats['family_totals'][fid]:,}**"
        flagship_cnt = f"{stats['family_tier_counts'][fid]['flagship']:,}"
        sub_cnt = stats["family_tier_counts"][fid]["subjournal"]
        sub_titles = stats["family_sub_counts"].get(fid, 0)
        oa_cnt = stats["family_tier_counts"][fid]["oa-series"]
        oa_label = " / ".join(stats["oa_shorts"].get(fid, []))

        if lang == "zh":
            sub_cell = f"{sub_cnt:,}（{sub_titles} 本）"
            oa_cell = f"{oa_cnt:,}（{oa_label}）" if oa_label else f"{oa_cnt:,}"
        else:
            sub_cell = f"{sub_cnt:,} ({sub_titles} titles)"
            oa_cell = f"{oa_cnt:,} ({oa_label})" if oa_label else f"{oa_cnt:,}"

        lines.append(f"| {fam['emoji']} **{label}** | {yr_cells} | {fam_total} | {flagship_cnt} | {sub_cell} | {oa_cell} |")

    tot_yr_cells = " | ".join(f"**{stats['year_totals'][yr]:,}**" for yr in years)
    tier = stats["tier_counts"]
    tot_label = "总计" if lang == "zh" else "Total"
    lines.append(
        f"| **{tot_label}** | {tot_yr_cells} | **{total:,}** | "
        f"**{tier['flagship']:,}** | **{tier['subjournal']:,}** | **{tier['oa-series']:,}** |"
    )

    lines.append("")
    res_tiers = stats["res_tier_counts"]
    res_j_cnt = stats["res_covered_journals"]
    if lang == "zh":
        lines.extend(
            [
                "### 实验结果图（Fig. 2–4 正刊与核心大子刊）",
                "",
                f"收录正刊 **{res_tiers['flagship']:,} 张** + 核心专刊大子刊 **{res_tiers['subjournal']:,} 张**，覆盖 **{res_j_cnt} 本** CNS 正刊与核心大子刊：",
                "",
                "| 结果图视觉范式 | 🟢 Cell | 🔴 Nature | 🔵 Science | 合计 | 直达浏览 |",
                "|---|---:|---:|---:|---:|---|",
            ]
        )
    else:
        lines.extend(
            [
                "### Experimental Result Figures (Fig. 2–4 Flagship & Major Sub-journals)",
                "",
                f"Indexing **{res_tiers['flagship']:,}** flagship + **{res_tiers['subjournal']:,}** major sub-journal plates across **{res_j_cnt}** CNS titles:",
                "",
                "| Result Visual Paradigm | 🟢 Cell | 🔴 Nature | 🔵 Science | Total | Browse |",
                "|---|---:|---:|---:|---:|---|",
            ]
        )

    res_browse = "浏览 ↗" if lang == "zh" else "Browse ↗"
    for row in stats["res_pat_rows"]:
        rname = row["name_zh"] if lang == "zh" else row["name_en"]
        rurl = f"{BASE_URL}/?section=results&pattern={row['id']}"
        lines.append(
            f"| {row['icon']} **{rname}** (`{row['id']}`) | {row['cell']:,} | {row['nature']:,} | {row['science']:,} | **{row['total']:,}** | [{res_browse}]({rurl}) |"
        )
    rf = stats["res_family_totals"]
    lines.append(
        f"| **{tot_label}** | **{rf['cell']:,}** | **{rf['nature']:,}** | **{rf['science']:,}** | **{res_total:,}** | [{res_browse}]({BASE_URL}/?section=results) |"
    )

    lines.append("")
    if lang == "zh":
        lines.extend(
            [
                "### 按学科方向划分",
                "",
                "| 学科方向 | 数量 | 占比 | 核心覆盖方向与示例链接 |",
                "|---|---:|---:|---|",
            ]
        )
    else:
        lines.extend(
            [
                "### Breakdown by Discipline",
                "",
                "| Discipline | Count | Share | Scope & Quick Link |",
                "|---|---:|---:|---|",
            ]
        )

    browse_label = "浏览 ↗" if lang == "zh" else "Browse ↗"
    for row in stats["disc_rows"]:
        name = row["name_zh"] if lang == "zh" else row["name_en"]
        desc = row["desc_zh"] if lang == "zh" else row["desc_en"]
        url = f"{BASE_URL}/?discipline={row['id']}"
        lines.append(
            f"| {row['icon']} **{name}** (`{row['id']}`) | **{row['count']:,}** | {row['pct']} | {desc} · [{browse_label}]({url}) |"
        )

    lines.append("")
    if lang == "zh":
        lines.extend(
            [
                "<details>",
                f"<summary>📚 <strong>展开查看全部 {covered} 本已收录期刊明细</strong></summary>",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "<details>",
                f"<summary>📚 <strong>Expand to view all {covered} covered journals</strong></summary>",
                "",
            ]
        )

    for fam in FAMILY_META:
        fid = fam["id"]
        items = stats["family_journals"].get(fid, [])
        fam_total = stats["family_totals"][fid]
        joined = " · ".join(f"*{it['title']}* ({it['count']:,})" for it in items)
        if lang == "zh":
            lines.append(f"- **{fam['emoji']} {fam['series_zh']}（{len(items)} 本 · {fam_total:,} 张）**：{joined}")
        else:
            lines.append(f"- **{fam['emoji']} {fam['series_en']} ({len(items)} titles · {fam_total:,} figures)**: {joined}")

    lines.extend(["", "</details>"])
    return "\n".join(lines)


def render_patterns(stats: dict[str, Any], lang: str) -> str:
    if lang == "zh":
        lines = [
            "| 标签 | 数量 | 含义与构图参考场景 | 直达筛选 |",
            "|---|---:|---|---|",
        ]
        filter_label = "筛选 ↗"
    else:
        lines = [
            "| Pattern Tag | Count | Description & Best Use Case | Filter Link |",
            "|---|---:|---|---|",
        ]
        filter_label = "Filter ↗"

    for row in stats["pat_rows"]:
        desc = row["desc_zh"] if lang == "zh" else row["desc_en"]
        url = f"{BASE_URL}/?pattern={row['id']}"
        lines.append(f"| {row['icon']} `{row['id']}` | **{row['count']:,}** | {desc} | [{filter_label}]({url}) |")
    return "\n".join(lines)


def replace_marker_block(text: str, key: str, body: str) -> str:
    start_marker = f"<!-- AUTO:{key}:START -->"
    end_marker = f"<!-- AUTO:{key}:END -->"
    start_count = text.count(start_marker)
    end_count = text.count(end_marker)
    if start_count != 1 or end_count != 1:
        raise ValueError(
            f"Expected exactly 1 pair of {start_marker} / {end_marker}, found {start_count} / {end_count}"
        )
    start_idx = text.index(start_marker) + len(start_marker)
    end_idx = text.index(end_marker)
    if end_idx < start_idx:
        raise ValueError(f"Marker order invalid for {key}")
    return f"{text[:start_idx]}\n{body.strip()}\n{text[end_idx:]}"


def sync_readmes(check: bool = False) -> list[str]:
    figures_payload = json.loads(FIGURES_PATH.read_text(encoding="utf-8"))
    result_payload = (
        json.loads(RESULT_FIGURES_PATH.read_text(encoding="utf-8"))
        if RESULT_FIGURES_PATH.exists()
        else {"meta": {}, "figures": []}
    )
    journals_cfg = json.loads(JOURNALS_PATH.read_text(encoding="utf-8"))
    stats = compute_stats(figures_payload, result_payload, journals_cfg)

    targets = [
        ("README.md", "zh"),
        ("README.en.md", "en"),
    ]
    changed: list[str] = []
    for filename, lang in targets:
        path = ROOT_DIR / filename
        if not path.exists():
            raise ValueError(f"Missing README file: {path}")
        original = path.read_text(encoding="utf-8")
        updated = original
        updated = replace_marker_block(updated, "BADGES", render_badges(stats, lang))
        updated = replace_marker_block(updated, "SCALE", render_scale(stats, lang))
        updated = replace_marker_block(updated, "PATTERNS", render_patterns(stats, lang))

        if updated != original:
            changed.append(filename)
            if not check:
                path.write_text(updated, encoding="utf-8", newline="\n")

    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify README.md and README.en.md are up to date without writing files.",
    )
    args = parser.parse_args()

    try:
        changed = sync_readmes(check=args.check)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.check:
        if changed:
            print(f"OUT OF SYNC: {', '.join(changed)} (run: python -X utf8 scripts/sync_readme_stats.py)")
            return 1
        print("README stats are up to date.")
        return 0

    if changed:
        print(f"Updated README stats in: {', '.join(changed)}")
    else:
        print("README stats already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
