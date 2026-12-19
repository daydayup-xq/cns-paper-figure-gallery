#!/usr/bin/env python3
"""Validate dataset integrity, taxonomy coverage, frontend bundles, Agent API, and README sync."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sync_readme_stats  # noqa: E402

DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
API_V1_DIR = ROOT_DIR / "api" / "v1"

REQUIRED_HERO_FIELDS = (
    "id",
    "title",
    "authors",
    "journal",
    "journal_slug",
    "family",
    "tier",
    "year",
    "discipline",
    "pattern",
    "figure_label",
    "doi",
    "license",
    "image",
    "highres",
    "paper",
    "palette",
    "w",
    "h",
)

REQUIRED_RESULT_FIELDS = REQUIRED_HERO_FIELDS + ("paper_id", "section", "fig_num")

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def main() -> int:
    errors: list[str] = []

    required_files = [
        ROOT_DIR / "index.html",
        ROOT_DIR / "agent.html",
        ROOT_DIR / "llms.txt",
        ROOT_DIR / "README.md",
        ROOT_DIR / "README.en.md",
        ROOT_DIR / "LICENSE",
        ROOT_DIR / ".nojekyll",
        ASSETS_DIR / "style.css",
        ASSETS_DIR / "i18n.js",
        ASSETS_DIR / "app.js",
        ASSETS_DIR / "boot.js",
        ASSETS_DIR / "hero-index.js",
        ASSETS_DIR / "results-index.js",
        DATA_DIR / "journals.json",
        DATA_DIR / "figures.json",
        DATA_DIR / "result_figures.json",
        API_V1_DIR / "manifest.json",
        API_V1_DIR / "search" / "topics.json",
    ]
    for path in required_files:
        if not path.exists() or (path.name != ".nojekyll" and path.stat().st_size == 0):
            errors.append(f"Missing or empty required file: {path}")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    journals_cfg = json.loads((DATA_DIR / "journals.json").read_text(encoding="utf-8"))
    payload = json.loads((DATA_DIR / "figures.json").read_text(encoding="utf-8"))
    figures = payload.get("figures", [])
    res_payload = json.loads((DATA_DIR / "result_figures.json").read_text(encoding="utf-8"))
    result_figures = res_payload.get("figures", [])

    valid_families = {x["id"] for x in journals_cfg["families"]}
    valid_tiers = {x["id"] for x in journals_cfg["tiers"]}
    valid_disciplines = {x["id"] for x in journals_cfg["disciplines"]}
    valid_patterns = {x["id"] for x in journals_cfg["patterns"]}
    valid_result_patterns = {x["id"] for x in journals_cfg["result_patterns"]}

    if len(figures) < 3000:
        errors.append(f"Expected >= 3000 hero figures in gallery, got {len(figures)}")
    if len(result_figures) < 1000:
        errors.append(f"Expected >= 1000 result figures in gallery, got {len(result_figures)}")

    seen_ids: set[str] = set()
    curated_ids: list[str] = []
    family_counts: Counter[str] = Counter()
    tier_counts: Counter[str] = Counter()
    year_counts: Counter[int] = Counter()
    disc_counts: Counter[str] = Counter()
    pat_counts: Counter[str] = Counter()
    cur_yr = datetime.now(timezone.utc).year

    for idx, fig in enumerate(figures):
        for field in REQUIRED_HERO_FIELDS:
            if field not in fig or fig[field] in (None, ""):
                errors.append(f"Hero #{idx} ({fig.get('id')}) missing field '{field}'")

        fid = fig.get("id", "")
        if fid in seen_ids:
            errors.append(f"Duplicate figure id: {fid}")
        seen_ids.add(fid)

        if fig.get("family") not in valid_families:
            errors.append(f"{fid}: invalid family {fig.get('family')}")
        if fig.get("tier") not in valid_tiers:
            errors.append(f"{fid}: invalid tier {fig.get('tier')}")
        if fig.get("discipline") not in valid_disciplines:
            errors.append(f"{fid}: invalid discipline {fig.get('discipline')}")
        if fig.get("pattern") not in valid_patterns:
            errors.append(f"{fid}: invalid pattern {fig.get('pattern')}")
        if not isinstance(fig.get("year"), int) or not (2024 <= fig["year"] <= cur_yr):
            errors.append(f"{fid}: year out of 2024-{cur_yr} range: {fig.get('year')}")
        if not str(fig.get("image", "")).startswith("https://"):
            errors.append(f"{fid}: invalid image URL {fig.get('image')}")
        if not isinstance(fig.get("w"), int) or fig["w"] <= 0 or not isinstance(fig.get("h"), int) or fig["h"] <= 0:
            errors.append(f"{fid}: invalid dimensions {fig.get('w')}x{fig.get('h')}")

        pal = fig.get("palette", [])
        if not isinstance(pal, list) or len(pal) < 5 or not all(isinstance(c, str) and HEX_RE.match(c) for c in pal):
            errors.append(f"{fid}: invalid palette {pal}")

        pc = fig.get("palette_curated")
        if pc is not None:
            if not isinstance(pc, dict):
                errors.append(f"{fid}: palette_curated must be an object")
            elif pc.get("status") == "verified":
                curated_ids.append(fid)
                roles = pc.get("roles")
                if not isinstance(roles, dict):
                    errors.append(f"{fid}: palette_curated.roles missing")
                else:
                    prim = roles.get("primary")
                    if not isinstance(prim, list) or not (3 <= len(prim) <= 6) or not all(isinstance(c, str) and HEX_RE.match(c) for c in prim):
                        errors.append(f"{fid}: palette_curated.roles.primary must have 3-6 HEX colors")
                    for role_key in ("accent", "neutral", "background"):
                        if not isinstance(roles.get(role_key), str) or not HEX_RE.match(roles[role_key]):
                            errors.append(f"{fid}: palette_curated.roles.{role_key} invalid HEX {roles.get(role_key)!r}")
                if not isinstance(pc.get("colorblind_safe"), bool):
                    errors.append(f"{fid}: palette_curated.colorblind_safe must be bool")
                if not isinstance(pc.get("layout_notes"), str) or not pc["layout_notes"].strip():
                    errors.append(f"{fid}: palette_curated.layout_notes must be non-empty string")
                if not isinstance(pc.get("verified_by"), str) or not pc["verified_by"].strip():
                    errors.append(f"{fid}: palette_curated.verified_by must be non-empty string")

        family_counts[fig.get("family", "")] += 1
        tier_counts[fig.get("tier", "")] += 1
        year_counts[int(fig.get("year", 0))] += 1
        disc_counts[fig.get("discipline", "")] += 1
        pat_counts[fig.get("pattern", "")] += 1

    # Validate result figures
    res_family_counts: Counter[str] = Counter()
    res_pat_counts: Counter[str] = Counter()
    for idx, fig in enumerate(result_figures):
        for field in REQUIRED_RESULT_FIELDS:
            if field not in fig or fig[field] in (None, ""):
                errors.append(f"Result #{idx} ({fig.get('id')}) missing field '{field}'")

        fid = fig.get("id", "")
        if fid in seen_ids:
            errors.append(f"Duplicate id across Hero/Result datasets: {fid}")
        seen_ids.add(fid)

        if fig.get("family") not in valid_families:
            errors.append(f"{fid}: invalid family {fig.get('family')}")
        if fig.get("tier") not in valid_tiers:
            errors.append(f"{fid}: invalid tier {fig.get('tier')}")
        if fig.get("discipline") not in valid_disciplines:
            errors.append(f"{fid}: invalid discipline {fig.get('discipline')}")
        if fig.get("pattern") not in valid_result_patterns:
            errors.append(f"{fid}: invalid result pattern {fig.get('pattern')}")
        if not isinstance(fig.get("fig_num"), int) or not (2 <= fig["fig_num"] <= 8):
            errors.append(f"{fid}: invalid fig_num {fig.get('fig_num')!r}")
        if not isinstance(fig.get("year"), int) or not (2024 <= fig["year"] <= cur_yr):
            errors.append(f"{fid}: year out of 2024-{cur_yr} range: {fig.get('year')}")
        if not str(fig.get("image", "")).startswith("https://"):
            errors.append(f"{fid}: invalid image URL {fig.get('image')}")
        if not isinstance(fig.get("w"), int) or fig["w"] <= 0 or not isinstance(fig.get("h"), int) or fig["h"] <= 0:
            errors.append(f"{fid}: invalid dimensions {fig.get('w')}x{fig.get('h')}")

        pal = fig.get("palette", [])
        if not isinstance(pal, list) or len(pal) < 5 or not all(isinstance(c, str) and HEX_RE.match(c) for c in pal):
            errors.append(f"{fid}: invalid palette {pal}")

        res_family_counts[fig.get("family", "")] += 1
        res_pat_counts[fig.get("pattern", "")] += 1

    # Check coverage across Hero & Result dimensions
    for fam in valid_families:
        if family_counts[fam] == 0:
            errors.append(f"Zero Hero figures found for family '{fam}'")
        if res_family_counts[fam] == 0:
            errors.append(f"Zero Result figures found for family '{fam}'")
    for tier in valid_tiers:
        if tier_counts[tier] == 0:
            errors.append(f"Zero Hero figures found for tier '{tier}'")
    for yr in (2024, 2025, 2026):
        if year_counts[yr] == 0:
            errors.append(f"Zero Hero figures found for year {yr}")
    for disc in valid_disciplines:
        if disc_counts[disc] == 0:
            errors.append(f"Zero Hero figures found for discipline '{disc}'")

    # Verify packed frontend JS bundles
    boot_text = (ASSETS_DIR / "boot.js").read_text(encoding="utf-8")
    hero_js_text = (ASSETS_DIR / "hero-index.js").read_text(encoding="utf-8")
    res_js_text = (ASSETS_DIR / "results-index.js").read_text(encoding="utf-8")
    if "window.CNS_BOOT =" not in boot_text:
        errors.append("assets/boot.js missing window.CNS_BOOT =")
    if "window.CNS_HERO_ROWS =" not in hero_js_text:
        errors.append("assets/hero-index.js missing window.CNS_HERO_ROWS =")
    if "window.CNS_RESULT_ROWS =" not in res_js_text:
        errors.append("assets/results-index.js missing window.CNS_RESULT_ROWS =")

    # Verify static Agent API v1 artifacts match verified palette_curated entries
    idx_path = API_V1_DIR / "index.json"
    cur_path = API_V1_DIR / "curated.json"
    items_dir = API_V1_DIR / "items"
    if not idx_path.exists() or not cur_path.exists() or not items_dir.is_dir():
        errors.append("Missing static Agent API files under api/v1/")
    else:
        try:
            idx_data = json.loads(idx_path.read_text(encoding="utf-8"))
            cur_data = json.loads(cur_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON in api/v1: {exc}")
            idx_data, cur_data = {}, {}

        expected_set = set(curated_ids)
        for label, obj in (("api/v1/index.json", idx_data), ("api/v1/curated.json", cur_data)):
            if obj.get("schema_version") != "1.0":
                errors.append(f"{label}: schema_version must be '1.0'")
            if obj.get("count") != len(expected_set):
                errors.append(f"{label}: count={obj.get('count')} != expected {len(expected_set)}")
            if not isinstance(obj.get("items"), list) or len(obj["items"]) != len(expected_set):
                errors.append(f"{label}: items length mismatch")
            if not str(obj.get("base_url", "")).startswith("https://"):
                errors.append(f"{label}: invalid base_url {obj.get('base_url')!r}")
            if not str(obj.get("updated_at", "")).strip():
                errors.append(f"{label}: empty updated_at")

        if isinstance(idx_data.get("items"), list):
            for it in idx_data["items"]:
                if it.get("id") not in expected_set:
                    errors.append(f"api/v1/index.json unexpected id {it.get('id')}")
                if not str(it.get("item_api_url", "")).startswith("https://"):
                    errors.append(f"api/v1/index.json invalid item_api_url for {it.get('id')}")
                pcols = it.get("primary_colors") or []
                if not (3 <= len(pcols) <= 6) or not all(isinstance(c, str) and HEX_RE.match(c) for c in pcols):
                    errors.append(f"api/v1/index.json invalid primary_colors for {it.get('id')}")

        cur_by_id: dict[str, dict] = {}
        if isinstance(cur_data.get("items"), list):
            for it in cur_data["items"]:
                cid = it.get("id", "")
                cur_by_id[cid] = it
                links = it.get("links") or {}
                for lk in ("gallery_page", "image_hd", "doi"):
                    if not str(links.get(lk, "")).startswith("https://"):
                        errors.append(f"api/v1/curated.json {cid}: invalid links.{lk}={links.get(lk)!r}")
                if links.get("pmc") is not None and not str(links["pmc"]).startswith("https://"):
                    errors.append(f"api/v1/curated.json {cid}: invalid links.pmc={links.get('pmc')!r}")
                if not str(((it.get("reference") or {}).get("layout_notes") or "")).strip():
                    errors.append(f"api/v1/curated.json {cid}: empty reference.layout_notes")

        actual_item_files = {p.name for p in items_dir.glob("*.json")}
        expected_item_files = {f"{cid}.json" for cid in expected_set}
        if actual_item_files != expected_item_files:
            errors.append(f"api/v1/items/*.json mismatch: expected {sorted(expected_item_files)}, got {sorted(actual_item_files)}")
        for cid in expected_set:
            ip = items_dir / f"{cid}.json"
            if ip.exists():
                item_payload = json.loads(ip.read_text(encoding="utf-8"))
                if item_payload != cur_by_id.get(cid):
                    errors.append(f"api/v1/items/{cid}.json differs from api/v1/curated.json entry")

    # Verify static Agent fast-search index, manifest.json, and llms.txt (schema 1.1)
    llms_path = ROOT_DIR / "llms.txt"
    manifest_path = API_V1_DIR / "manifest.json"
    search_dir = API_V1_DIR / "search"
    topics_idx_path = search_dir / "topics.json"
    search_stats = {"facets": 0, "topics": 0, "terms": 0, "docs": 0, "total_mb": 0.0}

    llms_size = llms_path.stat().st_size
    if llms_size > 16 * 1024:
        errors.append(f"llms.txt exceeds 16 KB budget ({llms_size} bytes)")
    manifest_size = manifest_path.stat().st_size
    if manifest_size > 32 * 1024:
        errors.append(f"api/v1/manifest.json exceeds 32 KB budget ({manifest_size} bytes)")

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"Invalid JSON in api/v1/manifest.json: {exc}")
        manifest = {}

    if manifest:
        if manifest.get("schema_version") != "1.1":
            errors.append(f"api/v1/manifest.json schema_version must be '1.1', got {manifest.get('schema_version')!r}")
        m_counts = manifest.get("counts") or {}
        expected_total = len(figures) + len(result_figures)
        if m_counts.get("hero") != len(figures):
            errors.append(f"manifest counts.hero={m_counts.get('hero')} != {len(figures)}")
        if m_counts.get("results") != len(result_figures):
            errors.append(f"manifest counts.results={m_counts.get('results')} != {len(result_figures)}")
        if m_counts.get("total") != expected_total:
            errors.append(f"manifest counts.total={m_counts.get('total')} != {expected_total}")
        if m_counts.get("curated") != len(curated_ids):
            errors.append(f"manifest counts.curated={m_counts.get('curated')} != {len(curated_ids)}")

        # Check facet shards
        facets_dir = search_dir / "facets"
        facet_files = sorted(facets_dir.glob("*.json")) if facets_dir.is_dir() else []
        search_stats["facets"] = len(facet_files)
        if len(facet_files) != manifest.get("facet_file_count"):
            errors.append(f"facet file count {len(facet_files)} != manifest.facet_file_count {manifest.get('facet_file_count')}")
        m_fcounts = manifest.get("facet_counts") or {}
        for sec in ("hero", "results"):
            sc = m_fcounts.get(sec) or {}
            for kind, prefix in (("discipline", "disc"), ("pattern", "pat"), ("color", "color"), ("family", "fam")):
                for key, cnt in (sc.get(kind) or {}).items():
                    if cnt > 0 and not (facets_dir / f"{sec}-{prefix}-{key}.json").exists():
                        errors.append(f"Missing facet shard: facets/{sec}-{prefix}-{key}.json")
        for fp in facet_files:
            fsz = fp.stat().st_size
            if fsz > 150 * 1024:
                errors.append(f"Facet shard exceeds 150 KB: {fp.name} ({fsz} bytes)")
            try:
                json.loads(fp.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"Invalid facet JSON {fp.name}: {exc}")

        # Check topics index & shards
        topics_dir = search_dir / "topics"
        try:
            topics_idx = json.loads(topics_idx_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid topics.json: {exc}")
            topics_idx = {}
        topic_list = topics_idx.get("topics") or []
        search_stats["topics"] = len(topic_list)
        if not topic_list:
            errors.append("api/v1/search/topics.json has no topics")
        for tentry in topic_list:
            slug = tentry.get("slug", "")
            tp = topics_dir / f"{slug}.json"
            if not tp.exists():
                errors.append(f"Missing topic shard: topics/{slug}.json")
                continue
            tsz = tp.stat().st_size
            if tsz > 150 * 1024:
                errors.append(f"Topic shard exceeds 150 KB: {tp.name} ({tsz} bytes)")
            try:
                json.loads(tp.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"Invalid topic JSON {tp.name}: {exc}")

        # Check inverted index term shards
        terms_dir = search_dir / "terms"
        term_files = sorted(terms_dir.glob("*.json")) if terms_dir.is_dir() else []
        search_stats["terms"] = len(term_files)
        if not term_files:
            errors.append("Missing term shards under api/v1/search/terms/")
        for tp in term_files:
            tsz = tp.stat().st_size
            if tsz > 150 * 1024:
                errors.append(f"Term shard exceeds 150 KB: {tp.name} ({tsz} bytes)")
            try:
                json.loads(tp.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"Invalid term JSON {tp.name}: {exc}")

        # Check chunked doc store covers every doc 0..expected_total-1
        docs_dir = search_dir / "docs"
        doc_files = sorted(docs_dir.glob("*.json")) if docs_dir.is_dir() else []
        search_stats["docs"] = len(doc_files)
        covered_docs: list[int] = []
        for dp in doc_files:
            dsz = dp.stat().st_size
            if dsz > 250 * 1024:
                errors.append(f"Doc chunk exceeds 250 KB: {dp.name} ({dsz} bytes)")
            try:
                chunk_obj = json.loads(dp.read_text(encoding="utf-8"))
                for it in chunk_obj.get("items") or []:
                    covered_docs.append(int(it["doc"]))
            except Exception as exc:
                errors.append(f"Invalid doc chunk JSON {dp.name}: {exc}")
        if sorted(covered_docs) != list(range(expected_total)):
            errors.append(f"Doc chunks do not contiguously cover 0..{expected_total - 1} (got {len(covered_docs)} docs)")

        total_search_bytes = sum(p.stat().st_size for p in search_dir.rglob("*.json")) if search_dir.is_dir() else 0
        search_stats["total_mb"] = round(total_search_bytes / (1024 * 1024), 2)

    # Verify README.md and README.en.md stats blocks match current datasets
    try:
        stale_readmes = sync_readme_stats.sync_readmes(check=True)
        if stale_readmes:
            errors.append(
                f"README stats out of sync ({', '.join(stale_readmes)}); "
                "run: python -X utf8 scripts/sync_readme_stats.py"
            )
    except ValueError as exc:
        errors.append(f"README stats sync check failed: {exc}")

    print("=== Gallery Validation Summary ===")
    print(f"Hero figures   : {len(figures)}")
    print(f"Result figures : {len(result_figures)}")
    print(f"Curated API    : {len(curated_ids)} verified items")
    print(
        f"Agent Search   : facets={search_stats['facets']}, topics={search_stats['topics']}, "
        f"terms={search_stats['terms']}, docs={search_stats['docs']} ({search_stats['total_mb']} MB)"
    )
    print(f"Hero Families  : {dict(family_counts)}")
    print(f"Result Families: {dict(res_family_counts)}")
    print(f"Hero Tiers     : {dict(tier_counts)}")
    print(f"Hero Years     : {dict(year_counts)}")
    print(f"Hero Discipl.  : {dict(disc_counts)}")
    print(f"Hero Patterns  : {dict(pat_counts)}")
    print(f"Result Patterns: {dict(res_pat_counts)}")

    if errors:
        print(f"\nFAILED with {len(errors)} error(s):")
        for e in errors[:20]:
            print(" -", e)
        return 1

    print("\nVALIDATION PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
