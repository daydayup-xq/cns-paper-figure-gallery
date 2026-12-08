#!/usr/bin/env python3
"""Build fast, deduplicated frontend JS bundles from data/figures.json & data/result_figures.json.

Produces:
  - assets/boot.js          (~70-120 KB instant startup payload: UI metadata, global counts,
                             all verified curated entries, and first viewport rows)
  - assets/hero-index.js    (packed tuple array for all Hero figures)
  - assets/results-index.js (packed tuple array for all Experimental Result figures)
"""

from __future__ import annotations

from collections import Counter
import colorsys
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"

JOURNALS_PATH = DATA_DIR / "journals.json"
HERO_JSON_PATH = DATA_DIR / "figures.json"
RESULT_JSON_PATH = DATA_DIR / "result_figures.json"

BOOT_JS_PATH = ASSETS_DIR / "boot.js"
HERO_JS_PATH = ASSETS_DIR / "hero-index.js"
RESULT_JS_PATH = ASSETS_DIR / "results-index.js"

FAMILIES = ("cell", "nature", "science")
TIERS = ("flagship", "subjournal", "oa-series")
DISCIPLINES = ("bio-med", "phys-eng", "energy-env", "mat-chem", "ai-comp", "inter-soc")
HERO_PATTERNS = ("graphical-abstract", "mechanism", "pipeline", "multipanel", "characterization")
RESULT_PATTERNS = (
    "quantitative-benchmark",
    "omics-matrix",
    "imaging-characterization",
    "structural-molecular",
    "spatial-system",
    "mechanism-validation",
)

NATURE_THUMB_PREFIX = "https://media.springernature.com/lw685/springer-static/image/art%3A"
NATURE_FULL_PREFIX = "https://media.springernature.com/full/springer-static/image/art%3A"
CELL_PREFIX = "https://ars.els-cdn.com/content/image/1-s2.0-"
PMC_PREFIX = "https://pmc-oa-opendata.s3.amazonaws.com/"


def compute_color_mask(hex_colors: list[str]) -> int:
    mask = 0
    neutral_cnt = 0
    for hx in hex_colors:
        s_hx = str(hx or "").strip().lstrip("#")
        if len(s_hx) != 6:
            continue
        try:
            r = int(s_hx[0:2], 16) / 255.0
            g = int(s_hx[2:4], 16) / 255.0
            b = int(s_hx[4:6], 16) / 255.0
        except ValueError:
            continue
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        deg = h * 360.0
        if s < 0.18 or l > 0.94 or l < 0.08:
            neutral_cnt += 1
            continue
        if 165.0 <= deg < 250.0:
            mask |= 1  # blue-teal
        elif deg >= 335.0 or deg < 22.0:
            mask |= 2  # red-coral
        elif 75.0 <= deg < 165.0:
            mask |= 4  # green-emerald
        elif 250.0 <= deg < 335.0:
            mask |= 8  # purple-violet
        else:
            mask |= 16  # amber-gold

    if neutral_cnt >= 3 or mask == 0:
        mask |= 32  # neutral-contrast
    return mask


def parse_date_num(fig: dict[str, Any]) -> int:
    raw = str(fig.get("pub_date") or "").strip()
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) >= 8:
        return int(digits[:8])
    return int(fig.get("year") or 0) * 10000 + 101


def compact_image_url(url: str) -> str:
    if url.startswith(NATURE_THUMB_PREFIX):
        return "N:" + url[len(NATURE_THUMB_PREFIX) :]
    if url.startswith(CELL_PREFIX):
        return "C:" + url[len(CELL_PREFIX) :]
    if url.startswith(PMC_PREFIX):
        return "P:" + url[len(PMC_PREFIX) :]
    return url


def derive_highres_url(thumb_url: str) -> str:
    if thumb_url.startswith(NATURE_THUMB_PREFIX):
        return NATURE_FULL_PREFIX + thumb_url[len(NATURE_THUMB_PREFIX) :]
    if thumb_url.startswith(CELL_PREFIX) and thumb_url.endswith(".jpg") and not thumb_url.endswith("_lrg.jpg"):
        return thumb_url[:-4] + "_lrg.jpg"
    return thumb_url


def pack_palette_hex30(palette: list[str]) -> str:
    cleaned = [str(c).strip().lstrip("#").lower() for c in (palette or [])[:5]]
    while len(cleaned) < 5:
        cleaned.append("2b5c8f")
    return "".join(c[:6].ljust(6, "0") for c in cleaned[:5])


def trim_caption(caption: str, limit: int = 320) -> str:
    txt = " ".join(str(caption or "").split())
    if len(txt) <= limit:
        return txt
    cut = txt[: limit - 1].rsplit(" ", 1)[0]
    if len(cut) < limit // 2:
        cut = txt[: limit - 1]
    return cut + "…"


def sort_figures(figures: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tier_rank = {t: i for i, t in enumerate(TIERS)}
    return sorted(
        figures,
        key=lambda f: (
            tier_rank.get(f.get("tier", ""), 9),
            -parse_date_num(f),
            -int(f.get("citations") or 0),
            int(f.get("fig_num") or 1),
            str(f.get("id") or ""),
        ),
    )


def summarize_counts(
    figures: list[dict[str, Any]],
    color_masks: list[int],
    color_families: list[dict[str, Any]],
) -> dict[str, Any]:
    fam_c: Counter[str] = Counter()
    tier_c: Counter[str] = Counter()
    yr_c: Counter[str] = Counter()
    disc_c: Counter[str] = Counter()
    pat_c: Counter[str] = Counter()
    j_c: Counter[str] = Counter()
    col_c: Counter[str] = Counter()

    for fig, cmask in zip(figures, color_masks):
        fam_c[fig["family"]] += 1
        tier_c[fig["tier"]] += 1
        yr_c[str(fig["year"])] += 1
        disc_c[fig["discipline"]] += 1
        pat_c[fig["pattern"]] += 1
        j_c[fig["journal_slug"]] += 1
        for cf in color_families:
            if cmask & int(cf["mask"]):
                col_c[cf["id"]] += 1

    return {
        "total": len(figures),
        "family": dict(fam_c),
        "tier": dict(tier_c),
        "year": dict(yr_c),
        "discipline": dict(disc_c),
        "pattern": dict(pat_c),
        "color": dict(col_c),
        "journals": dict(j_c),
    }


def build_bundles() -> dict[str, Any]:
    journals_cfg = json.loads(JOURNALS_PATH.read_text(encoding="utf-8"))
    hero_payload = json.loads(HERO_JSON_PATH.read_text(encoding="utf-8"))
    hero_figs = sort_figures(hero_payload.get("figures") or [])

    if RESULT_JSON_PATH.exists():
        res_payload = json.loads(RESULT_JSON_PATH.read_text(encoding="utf-8"))
        res_figs = sort_figures(res_payload.get("figures") or [])
    else:
        res_payload = {"meta": {}}
        res_figs = []

    fam_idx_map = {f: i for i, f in enumerate(FAMILIES)}
    tier_idx_map = {t: i for i, t in enumerate(TIERS)}
    disc_idx_map = {d: i for i, d in enumerate(DISCIPLINES)}
    hero_pat_idx_map = {p: i for i, p in enumerate(HERO_PATTERNS)}
    res_pat_idx_map = {p: i for i, p in enumerate(RESULT_PATTERNS)}
    color_families = journals_cfg.get("color_families") or []

    # Build deduplicated journal lookup table
    journals_table: list[list[Any]] = []
    journal_slug_to_idx: dict[str, int] = {}
    for j in journals_cfg.get("journals") or []:
        slug = j["slug"]
        journal_slug_to_idx[slug] = len(journals_table)
        journals_table.append(
            [
                slug,
                j["title"],
                j.get("short") or j["title"],
                fam_idx_map[j["family"]],
                tier_idx_map[j["tier"]],
            ]
        )

    for fig in hero_figs + res_figs:
        slug = fig["journal_slug"]
        if slug not in journal_slug_to_idx:
            journal_slug_to_idx[slug] = len(journals_table)
            journals_table.append(
                [
                    slug,
                    fig["journal"],
                    fig.get("journal_short") or fig["journal"],
                    fam_idx_map[fig["family"]],
                    tier_idx_map[fig["tier"]],
                ]
            )

    # Deduplicated license lookup table
    lic_counter: Counter[str] = Counter()
    for fig in hero_figs + res_figs:
        lic_counter[str(fig.get("license") or "OA")] += 1
    licenses_list = [lic for lic, _ in lic_counter.most_common()]
    lic_idx_map = {lic: i for i, lic in enumerate(licenses_list)}

    # Collect curated items cleanly for instant Palette & Agent modal startup
    curated_items: list[dict[str, Any]] = []
    curated_id_to_idx: dict[str, int] = {}
    for fig in hero_figs:
        pc = fig.get("palette_curated")
        if isinstance(pc, dict) and pc.get("status") == "verified":
            curated_id_to_idx[fig["id"]] = len(curated_items)
            curated_items.append(fig)

    # Pack Hero tuples
    hero_rows: list[list[Any]] = []
    hero_masks: list[int] = []
    for fig in hero_figs:
        pc = fig.get("palette_curated")
        if isinstance(pc, dict) and pc.get("status") == "verified":
            roles = pc.get("roles") or {}
            eff_pal = list(roles.get("primary") or []) + [roles.get("accent") or ""]
        else:
            eff_pal = fig.get("palette") or []
        cmask = compute_color_mask(eff_pal)
        hero_masks.append(cmask)

        thumb = str(fig.get("image") or "")
        hi = str(fig.get("highres") or thumb)
        expected_hi = derive_highres_url(thumb)
        authors_str = ", ".join((fig.get("authors") or [])[:5])

        row: list[Any] = [
            fig["id"],
            journal_slug_to_idx[fig["journal_slug"]],
            int(fig["year"]),
            parse_date_num(fig),
            disc_idx_map[fig["discipline"]],
            hero_pat_idx_map[fig["pattern"]],
            str(fig.get("figure_label") or "Fig. 1"),
            str(fig.get("title") or ""),
            authors_str,
            str(fig.get("doi") or ""),
            str(fig.get("pmcid") or ""),
            lic_idx_map[str(fig.get("license") or "OA")],
            int(fig.get("citations") or 0),
            compact_image_url(thumb),
            int(fig.get("w") or 1200),
            int(fig.get("h") or 800),
            pack_palette_hex30(fig.get("palette") or []),
            cmask,
            trim_caption(fig.get("caption") or ""),
            curated_id_to_idx.get(fig["id"], -1),
        ]
        if hi and hi != expected_hi:
            row.append(hi)
        hero_rows.append(row)

    # Pack Result tuples + paper_id result counts
    res_rows: list[list[Any]] = []
    res_masks: list[int] = []
    paper_fig_counts: Counter[str] = Counter()
    for fig in res_figs:
        cmask = compute_color_mask(fig.get("palette") or [])
        res_masks.append(cmask)

        pid = str(fig.get("paper_id") or "")
        if pid:
            paper_fig_counts[pid] += 1

        thumb = str(fig.get("image") or "")
        hi = str(fig.get("highres") or thumb)
        expected_hi = derive_highres_url(thumb)
        authors_str = ", ".join((fig.get("authors") or [])[:5])
        elems_str = " ".join(str(x) for x in (fig.get("elements") or []))

        row = [
            fig["id"],
            journal_slug_to_idx[fig["journal_slug"]],
            int(fig["year"]),
            parse_date_num(fig),
            disc_idx_map[fig["discipline"]],
            res_pat_idx_map[fig["pattern"]],
            str(fig.get("figure_label") or f"Fig. {fig.get('fig_num', 2)}"),
            str(fig.get("title") or ""),
            authors_str,
            str(fig.get("doi") or ""),
            str(fig.get("pmcid") or ""),
            lic_idx_map[str(fig.get("license") or "OA")],
            int(fig.get("citations") or 0),
            compact_image_url(thumb),
            int(fig.get("w") or 1200),
            int(fig.get("h") or 800),
            pack_palette_hex30(fig.get("palette") or []),
            cmask,
            trim_caption(fig.get("caption") or ""),
            int(fig.get("fig_num") or 2),
            elems_str,
            pid,
        ]
        if hi and hi != expected_hi:
            row.append(hi)
        res_rows.append(row)

    hero_counts = summarize_counts(hero_figs, hero_masks, color_families)
    result_counts = summarize_counts(res_figs, res_masks, color_families)

    hero_years = sorted({int(f["year"]) for f in hero_figs}, reverse=True)
    res_years = sorted({int(f["year"]) for f in res_figs}, reverse=True)
    updated_at = str((hero_payload.get("meta") or {}).get("updated_at") or "").strip()
    res_updated = str((res_payload.get("meta") or {}).get("updated_at") or "").strip()
    if res_updated > updated_at:
        updated_at = res_updated
    if not updated_at:
        updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    boot_payload = {
        "v": "20261208a",
        "meta": {
            "updated_at": updated_at,
            "hero_years": hero_years,
            "result_years": res_years,
        },
        "journals": journals_table,
        "licenses": licenses_list,
        "families": list(FAMILIES),
        "tiers": list(TIERS),
        "disciplines": list(DISCIPLINES),
        "heroPats": list(HERO_PATTERNS),
        "resultPats": list(RESULT_PATTERNS),
        "colorFamilies": [
            [cf["id"], int(cf["mask"]), cf["swatch"], cf["name"], cf["name_zh"]]
            for cf in color_families
        ],
        "heroCounts": hero_counts,
        "resultCounts": result_counts,
        "paperResultCounts": dict(paper_fig_counts),
        "curatedItems": curated_items,
        "initialHeroRows": hero_rows[:48],
        "initialResultRows": res_rows[:36],
    }

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    BOOT_JS_PATH.write_text(
        f"window.CNS_BOOT = {json.dumps(boot_payload, ensure_ascii=False, separators=(',', ':'))};\n",
        encoding="utf-8",
        newline="\n",
    )
    HERO_JS_PATH.write_text(
        f"window.CNS_HERO_ROWS = {json.dumps(hero_rows, ensure_ascii=False, separators=(',', ':'))};\n"
        'if (window.__cnsOnBundle) window.__cnsOnBundle("hero");\n',
        encoding="utf-8",
        newline="\n",
    )
    RESULT_JS_PATH.write_text(
        f"window.CNS_RESULT_ROWS = {json.dumps(res_rows, ensure_ascii=False, separators=(',', ':'))};\n"
        'if (window.__cnsOnBundle) window.__cnsOnBundle("results");\n',
        encoding="utf-8",
        newline="\n",
    )

    return {
        "hero_total": len(hero_rows),
        "result_total": len(res_rows),
        "boot_kb": round(BOOT_JS_PATH.stat().st_size / 1024, 1),
        "hero_mb": round(HERO_JS_PATH.stat().st_size / (1024 * 1024), 2),
        "results_mb": round(RESULT_JS_PATH.stat().st_size / (1024 * 1024), 2),
    }


def main() -> int:
    stats = build_bundles()
    print(
        f"Built frontend bundles: boot={stats['boot_kb']} KB, "
        f"hero-index={stats['hero_mb']} MB ({stats['hero_total']} rows), "
        f"results-index={stats['results_mb']} MB ({stats['result_total']} rows)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
