#!/usr/bin/env python3
"""Crawl CNS experimental result figures (Fig. 2-4) seeded from data/figures.json.

Reuses existing DOI / PII / PMCID seeds without redundant OpenAlex lookups:
  - Nature (10.1038/...): media.springernature.com Fig2..Fig4_HTML.png + PMC S3 JATS captions
  - Cell (10.1016/...): ars.els-cdn.com PII -gr2..-gr4.jpg + PMC S3 JATS/image fallback
  - Science (10.1126/...): AWS pmc-oa-opendata S3 JATS XML + f0002..f0004 resolution
"""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import time
from typing import Any
from urllib.parse import quote
import xml.etree.ElementTree as ET

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import crawl_cns_figures as hero_crawler  # noqa: E402

ROOT_DIR = SCRIPTS_DIR.parent
DATA_DIR = ROOT_DIR / "data"
JOURNALS_PATH = DATA_DIR / "journals.json"
FIGURES_JSON_PATH = DATA_DIR / "figures.json"
RESULT_FIGURES_JSON_PATH = DATA_DIR / "result_figures.json"
S3_BASE = "https://pmc-oa-opendata.s3.amazonaws.com"

CELL_PII_IMG_RE = re.compile(r"/(1-s2\.0-[A-Za-z0-9]+)-(?:gr|fx)1(?:_lrg)?\.(?:jpg|jpeg|png)$", re.I)

RESULT_PATTERN_RULES: dict[str, tuple[str, ...]] = {
    "structural-molecular": (
        "cryo-em",
        "cryo-electron",
        "crystal structure",
        "electron density",
        "atomic model",
        "atomic-resolution",
        "ribbon",
        "active site",
        "binding pocket",
        "conformation",
        "structural basis",
        "x-ray structure",
        "angstrom",
        "domain architecture",
        "oligomer",
        "complex structure",
        "docking",
        "alphafold",
        "protein structure",
        "band structure",
        "wavefunction",
        "crystal lattice",
    ),
    "spatial-system": (
        "spatial transcriptom",
        "visium",
        "merfish",
        "slide-seq",
        "spatial distribution",
        "spatial map",
        "brain region",
        "hippocampus",
        "cortex",
        "connectome",
        "atlas",
        "geographic",
        "global map",
        "world map",
        "latitude",
        "longitude",
        "climate",
        "warming",
        "precipitation",
        "glacier",
        "ecosystem",
        "trajectory",
        "spatiotemporal",
        "epidemiolog",
        "urban",
    ),
    "imaging-characterization": (
        "microscopy",
        "confocal",
        "immunofluorescence",
        "staining",
        "live-cell imaging",
        "super-resolution",
        "tem ",
        "sem ",
        "afm ",
        "stem ",
        "eds ",
        "eels",
        "xrd",
        "xps",
        "ftir",
        "raman",
        "spectroscop",
        "tomography",
        "histology",
        "h&e",
        "immunohistochemistry",
        "scale bar",
        "representative images",
        "morphology",
        "nanoparticle",
        "cross-section",
    ),
    "omics-matrix": (
        "heatmap",
        "heat map",
        "umap",
        "t-sne",
        "tsne",
        "single-cell",
        "scrna-seq",
        "snrna-seq",
        "atac-seq",
        "volcano plot",
        "manhattan",
        "enrichment",
        "kegg",
        "gene ontology",
        "differential expression",
        "pseudotime",
        "dotplot",
        "dot plot",
        "interactome",
        "phylogen",
        "cladogram",
        "genome-wide",
        "chromatin",
        "methylation",
        "proteomics",
        "metabolomics",
        "multi-omics",
    ),
    "mechanism-validation": (
        "proposed mechanism",
        "working model",
        "schematic",
        "signaling pathway",
        "signalling pathway",
        "feedback loop",
        "rescue experiment",
        "knockout",
        "crispr",
        "loss-of-function",
        "gain-of-function",
        "phase diagram",
        "catalytic cycle",
        "reaction mechanism",
        "theoretical model",
        "analytical model",
        "molecular dynamics",
        "in vivo validation",
        "regulation of",
    ),
    "quantitative-benchmark": (
        "benchmark",
        "ablation",
        "outperforms",
        "baseline",
        "accuracy",
        "auroc",
        "roc curve",
        "kaplan-meier",
        "survival",
        "hazard ratio",
        "dose-response",
        "ic50",
        "ec50",
        "cyclic voltammetry",
        "galvanostatic",
        "efficiency",
        "cycle life",
        "rate capability",
        "quantification",
        "comparison of",
        "performance",
        "error bars",
        "anova",
        "fold change",
    ),
}

ELEMENT_TAG_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("heatmap", ("heatmap", "heat map")),
    ("umap", ("umap", "t-sne", "tsne")),
    ("single-cell", ("single-cell", "scrna", "snrna")),
    ("volcano", ("volcano", "differential expression")),
    ("survival", ("kaplan-meier", "survival", "hazard ratio")),
    ("roc", ("auroc", "roc curve", "precision-recall")),
    ("benchmark", ("benchmark", "outperforms", "baseline")),
    ("ablation", ("ablation",)),
    ("confocal", ("confocal", "immunofluorescence", "fluorescence microscopy")),
    ("tem-sem", ("tem ", "sem ", "afm ", "electron microscopy")),
    ("cryo-em", ("cryo-em", "cryo-electron", "electron density")),
    ("spectra", ("spectroscop", "raman", "ftir", "nmr", "mass spectrom")),
    ("xrd-xps", ("xrd", "xps", "diffraction")),
    ("spatial", ("spatial transcriptom", "visium", "merfish", "spatial map")),
    ("map", ("global map", "world map", "geographic", "climate", "latitude")),
    ("phase-diagram", ("phase diagram",)),
    ("schematic", ("schematic", "working model", "pathway")),
]


def is_valid_image_bytes(data: bytes) -> bool:
    if len(data) < 12000:
        return False
    if data.startswith(b"\x89PNG\r\n\x1a\n") or data.startswith(b"\xff\xd8"):
        return True
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return True
    return False


def classify_result_pattern(caption: str, title: str, discipline: str, fig_num: int) -> str:
    cap_l = (caption or "").lower()
    tit_l = (title or "").lower()
    scores: dict[str, int] = {k: 0 for k in RESULT_PATTERN_RULES}
    for pat, kws in RESULT_PATTERN_RULES.items():
        for kw in kws:
            if kw in cap_l:
                scores[pat] += 3
            if kw in tit_l:
                scores[pat] += 1

    best_pat, best_score = max(scores.items(), key=lambda kv: kv[1])
    if best_score > 0:
        return best_pat

    if discipline == "ai-comp":
        return "quantitative-benchmark"
    if discipline in ("energy-env", "phys-eng"):
        return "quantitative-benchmark"
    if discipline == "mat-chem":
        return "imaging-characterization"
    if discipline == "inter-soc":
        return "spatial-system"
    return "mechanism-validation" if fig_num >= 4 else "quantitative-benchmark"


def extract_result_elements(caption: str, title: str) -> list[str]:
    txt = f"{caption} {title}".lower()
    tags: list[str] = []
    for tag, kws in ELEMENT_TAG_RULES:
        if any(kw in txt for kw in kws):
            tags.append(tag)
            if len(tags) >= 4:
                break
    return tags


def parse_pmc_figs_from_xml(xml_text: str, target_nums: tuple[int, ...]) -> dict[int, dict[str, Any]]:
    if not xml_text:
        return {}
    try:
        root = ET.fromstring(xml_text)
    except Exception:
        return {}

    parsed: dict[int, dict[str, Any]] = {}
    figs = [el for el in root.iter() if el.tag.endswith("}fig") or el.tag == "fig"]
    for fig in figs:
        fig_id = (fig.get("id") or "").lower()
        fig_type = (fig.get("fig-type") or "").lower()
        lbl = ""
        cap_parts: list[str] = []
        hrefs: list[str] = []

        for child in fig.iter():
            tag = child.tag.split("}")[-1]
            if tag == "label" and not lbl:
                lbl = hero_crawler.clean_text("".join(child.itertext()))
            elif tag == "caption":
                cap_parts.append(hero_crawler.clean_text("".join(child.itertext())))
            elif tag == "graphic":
                for k_attr, v_attr in child.attrib.items():
                    if k_attr.endswith("href") and v_attr:
                        hrefs.append(v_attr.strip())

        combined_id = f"{fig_id} {fig_type} {lbl}".lower()
        if any(skip in combined_id for skip in ("ext", "supp", "scheme", "table", "video", "box", "ga", "fx", "undfig")):
            continue

        num: int | None = None
        m_lbl = re.match(r"^(?:fig(?:ure)?\.?\s*)?(\d+)\b", lbl.strip(), re.I)
        if m_lbl:
            num = int(m_lbl.group(1))
        else:
            m_id = re.search(r"(?:fig|gr|f)0*(\d+)\b", fig_id, re.I)
            if m_id:
                num = int(m_id.group(1))

        if num is None or num not in target_nums or num in parsed:
            continue

        cap = " ".join(p for p in cap_parts if p).strip()
        if any(skip in cap[:120].lower() for skip in ("extended data", "supplementary")):
            continue

        parsed[num] = {
            "label": f"Fig. {num}",
            "caption": cap,
            "hrefs": hrefs,
        }
    return parsed


def fetch_pmc_s3_index(sess: Any, pmcid: str, target_nums: tuple[int, ...]) -> tuple[dict[int, dict[str, Any]], list[str]]:
    """Fetch S3 directory listing + JATS XML captions once per paper."""
    if not pmcid:
        return {}, []
    try:
        r = sess.get(f"{S3_BASE}/", params={"list-type": "2", "prefix": f"{pmcid}."}, timeout=8)
        if r.status_code != 200:
            return {}, []
        keys = re.findall(r"<Key>([^<]+)</Key>", r.text)
    except Exception:
        return {}, []

    img_keys = [
        k for k in keys
        if re.search(r"\.(?:webp|jpg|jpeg|png)$", k, re.I)
        and not any(bad in k.lower() for bad in ("supplement", "extended", "edf", "thumb"))
    ]
    xml_keys = [k for k in keys if k.endswith(".xml")]
    xml_text = ""
    if xml_keys:
        try:
            rx = sess.get(f"{S3_BASE}/{quote(xml_keys[0], safe='/')}", timeout=8)
            if rx.status_code == 200 and "<fig" in rx.text:
                xml_text = rx.text
        except Exception:
            pass

    xml_figs = parse_pmc_figs_from_xml(xml_text, target_nums) if xml_text else {}
    return xml_figs, img_keys


def match_s3_key_for_fig(n: int, xml_figs: dict[int, dict[str, Any]], img_keys: list[str]) -> str:
    if not img_keys:
        return ""
    xml_entry = xml_figs.get(n)
    if xml_entry:
        for href in xml_entry.get("hrefs") or []:
            h_stem = Path(href).stem.lower()
            match = next(
                (ik for ik in img_keys if Path(ik).name.lower() == href.lower() or Path(ik).stem.lower() == h_stem),
                None,
            )
            if match:
                return match

    pat = re.compile(rf"(?:^|[-_])(?:f0*{n}|fig0*{n}|gr0*{n})(?:[-_.]|$)", re.I)
    for k in sorted(img_keys):
        name = Path(k).name.lower()
        if pat.search(name):
            return k
    return ""


def decode_and_quality_check(raw_bytes: bytes) -> tuple[int, int, list[str]] | None:
    if not is_valid_image_bytes(raw_bytes):
        return None
    if hero_crawler.PILImage is not None:
        try:
            w, h, pal = hero_crawler.extract_with_pil(raw_bytes)
        except Exception:
            return None
    else:
        w, h, samples = hero_crawler.extract_png_samples_pure(raw_bytes)
        if w <= 0 or h <= 0:
            w, h = hero_crawler.get_image_dimensions_pure(raw_bytes)
        pal = hero_crawler.select_distinct_palette(samples, 5) if samples else hero_crawler.select_distinct_palette([], 5)

    if w < 320 or h < 200:
        return None
    ratio = max(w / max(h, 1), h / max(w, 1))
    if ratio > 3.8:
        return None
    if len(pal) < 5:
        pal = hero_crawler.select_distinct_palette([], 5)
    return w, h, pal


def resolve_seed_paper(
    seed: dict[str, Any],
    fig_nums: tuple[int, ...],
    existing_ids: set[str],
) -> list[dict[str, Any]]:
    sess = hero_crawler.make_session()
    pmcid = (seed.get("pmcid") or "").strip()
    xml_figs: dict[int, dict[str, Any]] = {}
    img_keys: list[str] = []

    if pmcid:
        xml_figs, img_keys = fetch_pmc_s3_index(sess, pmcid, fig_nums)

    family = seed["family"]
    doi = seed["doi"]
    seed_img = seed["image"]
    pii_match = CELL_PII_IMG_RE.search(seed_img)

    out_records: list[dict[str, Any]] = []
    for n in fig_nums:
        res_id = f"{seed['id']}-fig{n}"
        if res_id in existing_ids:
            continue

        thumb_url = ""
        highres_url = ""
        if family == "nature" and "_Fig1_HTML." in seed_img:
            if xml_figs and n not in xml_figs:
                continue
            thumb_url = seed_img.replace("_Fig1_HTML.", f"_Fig{n}_HTML.")
            highres_url = (seed.get("highres") or seed_img).replace("_Fig1_HTML.", f"_Fig{n}_HTML.")
        elif family == "cell" and pii_match:
            if xml_figs and n not in xml_figs:
                continue
            pii_tok = pii_match.group(1)
            thumb_url = f"https://ars.els-cdn.com/content/image/{pii_tok}-gr{n}.jpg"
            highres_url = f"https://ars.els-cdn.com/content/image/{pii_tok}-gr{n}_lrg.jpg"
        else:
            s3_key = match_s3_key_for_fig(n, xml_figs, img_keys)
            if not s3_key:
                continue
            thumb_url = f"{S3_BASE}/{quote(s3_key, safe='/')}"
            highres_url = thumb_url

        if not thumb_url or thumb_url == seed_img:
            continue

        try:
            r = sess.get(thumb_url, timeout=8)
            if r.status_code != 200:
                continue
            decoded = decode_and_quality_check(r.content)
            if decoded is None:
                continue
        except Exception:
            continue

        w, h, pal = decoded
        caption = (xml_figs.get(n) or {}).get("caption") or ""
        pattern = classify_result_pattern(caption, seed["title"], seed["discipline"], n)
        elements = extract_result_elements(caption, seed["title"])

        out_records.append(
            {
                "id": res_id,
                "paper_id": seed["id"],
                "section": "results",
                "fig_num": n,
                "figure_label": f"Fig. {n}",
                "title": seed["title"],
                "authors": seed.get("authors") or [],
                "journal": seed["journal"],
                "journal_short": seed.get("journal_short") or seed["journal"],
                "journal_slug": seed["journal_slug"],
                "family": family,
                "tier": seed["tier"],
                "year": int(seed["year"]),
                "pub_date": seed.get("pub_date") or f"{seed['year']}-01-01",
                "discipline": seed["discipline"],
                "pattern": pattern,
                "elements": elements,
                "caption": caption[:900],
                "doi": doi,
                "pmcid": pmcid,
                "license": seed["license"],
                "oa_status": seed.get("oa_status") or "oa",
                "citations": int(seed.get("citations") or 0),
                "image": thumb_url,
                "highres": highres_url or thumb_url,
                "paper": seed["paper"],
                "pmc_url": seed.get("pmc_url") or "",
                "palette": pal,
                "w": w,
                "h": h,
            }
        )
    return out_records


def write_result_outputs(journals_cfg: dict[str, Any], records: list[dict[str, Any]]) -> None:
    tier_rank = {"flagship": 0, "subjournal": 1, "oa-series": 2}
    records.sort(
        key=lambda r: (
            tier_rank.get(r["tier"], 9),
            -int(str(r.get("pub_date") or f"{r['year']}-01-01").replace("-", "")[:8]),
            -int(r.get("citations") or 0),
            int(r.get("fig_num") or 9),
            r.get("id", ""),
        )
    )
    meta = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total": len(records),
        "years": sorted({int(r["year"]) for r in records}, reverse=True),
        "families": journals_cfg["families"],
        "tiers": journals_cfg["tiers"],
        "disciplines": journals_cfg["disciplines"],
        "result_patterns": journals_cfg["result_patterns"],
    }
    RESULT_FIGURES_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FIGURES_JSON_PATH.write_text(
        json.dumps({"meta": meta, "figures": records}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--merge", action="store_true", help="Merge with existing data/result_figures.json")
    parser.add_argument("--max-new", type=int, default=2400, help="Max new result figures to harvest")
    parser.add_argument("--tiers", nargs="+", default=["flagship"], help="Seed tiers to crawl (flagship, subjournal, oa-series)")
    parser.add_argument("--fig-nums", nargs="+", type=int, default=[2, 3, 4], help="Figure numbers to harvest")
    parser.add_argument("--nature-cap", type=int, default=1200, help="Soft quota for new Nature result figures (0 = unlimited)")
    parser.add_argument("--cell-cap", type=int, default=750, help="Soft quota for new Cell result figures (0 = unlimited)")
    parser.add_argument("--science-cap", type=int, default=450, help="Soft quota for new Science result figures (0 = unlimited)")
    parser.add_argument("--workers", type=int, default=28, help="Concurrent worker count")
    args = parser.parse_args()

    journals_cfg = json.loads(JOURNALS_PATH.read_text(encoding="utf-8"))
    hero_payload = json.loads(FIGURES_JSON_PATH.read_text(encoding="utf-8"))
    hero_figs = hero_payload.get("figures") or []

    existing_by_id: dict[str, dict[str, Any]] = {}
    if args.merge and RESULT_FIGURES_JSON_PATH.exists():
        old_payload = json.loads(RESULT_FIGURES_JSON_PATH.read_text(encoding="utf-8"))
        for rec in old_payload.get("figures") or []:
            if rec.get("id"):
                existing_by_id[rec["id"]] = rec

    fig_nums = tuple(sorted({int(n) for n in args.fig_nums if 2 <= int(n) <= 8}))
    target_tiers = set(args.tiers)
    tier_rank = {"flagship": 0, "subjournal": 1, "oa-series": 2}

    # Group seed papers by family, prioritizing PMC XML coverage + recency + citations
    by_family: dict[str, list[dict[str, Any]]] = {"nature": [], "cell": [], "science": []}
    for fig in hero_figs:
        if fig.get("tier") not in target_tiers:
            continue
        fam = fig.get("family")
        if fam not in by_family:
            continue
        # Skip seed paper if all target fig numbers already exist
        if all(f"{fig['id']}-fig{n}" in existing_by_id for n in fig_nums):
            continue
        by_family[fam].append(fig)

    for fam in by_family:
        interleaved_fam: list[dict[str, Any]] = []
        for tier_name in ("flagship", "subjournal", "oa-series"):
            by_journal: dict[str, list[dict[str, Any]]] = {}
            for f in by_family[fam]:
                if f.get("tier") == tier_name:
                    by_journal.setdefault(f.get("journal_slug", ""), []).append(f)
            for slug in by_journal:
                by_journal[slug].sort(
                    key=lambda f: (
                        1 if (f.get("pmcid") or "").strip() else 0,
                        str(f.get("pub_date") or f"{f.get('year', 0)}-01-01"),
                        int(f.get("citations") or 0),
                    ),
                    reverse=True,
                )
            slugs = sorted(by_journal.keys(), key=lambda s: (-len(by_journal[s]), s))
            idx = 0
            while True:
                added = False
                for s in slugs:
                    lst = by_journal[s]
                    if idx < len(lst):
                        interleaved_fam.append(lst[idx])
                        added = True
                if not added:
                    break
                idx += 1
        by_family[fam] = interleaved_fam

    fam_caps = {
        "nature": args.nature_cap if args.nature_cap > 0 else 10**9,
        "cell": args.cell_cap if args.cell_cap > 0 else 10**9,
        "science": args.science_cap if args.science_cap > 0 else 10**9,
    }
    print(
        f"Seed pool (existing results={len(existing_by_id)}): "
        f"nature={len(by_family['nature'])}, cell={len(by_family['cell'])}, science={len(by_family['science'])}",
        flush=True,
    )

    if args.max_new <= 0:
        write_result_outputs(journals_cfg, list(existing_by_id.values()))
        return 0

    fam_pos = {"nature": 0, "cell": 0, "science": 0}
    new_records: list[dict[str, Any]] = []
    new_fam_counts: Counter[str] = Counter()
    existing_ids = set(existing_by_id.keys())
    t0 = time.time()
    last_ckpt = 0
    papers_checked = 0

    while len(new_records) < args.max_new:
        batch: list[dict[str, Any]] = []
        round_added = True
        while len(batch) < max(args.workers * 2, 48) and round_added:
            round_added = False
            for fam in ("cell", "nature", "science"):
                if new_fam_counts[fam] >= fam_caps[fam]:
                    continue
                pos = fam_pos[fam]
                lst = by_family[fam]
                if pos < len(lst):
                    batch.append(lst[pos])
                    fam_pos[fam] = pos + 1
                    round_added = True
        if not batch:
            break

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(resolve_seed_paper, seed, fig_nums, existing_ids) for seed in batch]
            for fut in as_completed(futs):
                papers_checked += 1
                try:
                    recs = fut.result()
                except Exception:
                    recs = []
                for rec in recs:
                    fam = rec["family"]
                    if len(new_records) >= args.max_new:
                        break
                    if new_fam_counts[fam] >= fam_caps[fam]:
                        continue
                    if rec["id"] in existing_ids:
                        continue
                    existing_ids.add(rec["id"])
                    new_records.append(rec)
                    new_fam_counts[fam] += 1

        print(
            f"  Progress: papers={papers_checked}, new={len(new_records)}/{args.max_new} "
            f"(nature={new_fam_counts['nature']}, cell={new_fam_counts['cell']}, science={new_fam_counts['science']}) "
            f"[{time.time() - t0:.1f}s]",
            flush=True,
        )
        if len(new_records) - last_ckpt >= 300:
            last_ckpt = len(new_records)
            merged = dict(existing_by_id)
            for rec in new_records:
                merged[rec["id"]] = rec
            write_result_outputs(journals_cfg, list(merged.values()))

    merged = dict(existing_by_id)
    for rec in new_records:
        merged[rec["id"]] = rec
    all_records = list(merged.values())
    write_result_outputs(journals_cfg, all_records)
    print(
        f"Done in {time.time() - t0:.1f}s: added {len(new_records)} result figures "
        f"(total={len(all_records)}; patterns={dict(Counter(r['pattern'] for r in all_records))}).",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
