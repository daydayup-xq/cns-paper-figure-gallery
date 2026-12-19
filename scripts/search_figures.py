#!/usr/bin/env python3
"""Zero-dependency CLI search client for CNS Paper Figure Gallery static Agent API.

Demonstrates the exact 1-hop (curated / facet / topic) and 2-hop (inverted index
prefix -> doc chunks) retrieval protocol over local files or HTTPS (--remote).
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from typing import Any
from urllib.request import urlopen

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_BASE_URL = "https://daydayup-xq.github.io/cns-paper-figure-gallery"
TOKEN_RE = re.compile(r"[a-z][a-z0-9-]{2,24}")

TIER_RANK = {"flagship": 0, "subjournal": 1, "oa-series": 2}


class StaticClient:
    def __init__(self, remote: bool, base_url: str) -> None:
        self.remote = remote
        self.base_url = base_url.rstrip("/")
        self.fetches: list[str] = []

    def get_json(self, rel_path: str) -> Any:
        rel_path = rel_path.lstrip("/")
        self.fetches.append(rel_path)
        if self.remote:
            url = f"{self.base_url}/{rel_path}"
            with urlopen(url, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        local_path = ROOT_DIR / rel_path
        return json.loads(local_path.read_text(encoding="utf-8"))

    def exists_local(self, rel_path: str) -> bool:
        if self.remote:
            return False
        return (ROOT_DIR / rel_path.lstrip("/")).exists()


def normalize_slug(q: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", q.strip().lower()).strip("-")


def tokenize_query(q: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for raw in TOKEN_RE.findall(q.lower()):
        tok = raw.strip("-")
        if len(tok) >= 3 and tok[0].isalpha() and tok not in seen:
            seen.add(tok)
            out.append(tok)
    return out


def matches_filters(item: dict[str, Any], args: argparse.Namespace) -> bool:
    if args.section != "all" and item.get("sec") != args.section:
        return False
    if args.discipline and item.get("disc") != args.discipline:
        return False
    if args.pattern and item.get("pat") != args.pattern:
        return False
    if args.family and item.get("fam") != args.family:
        return False
    if args.tier and item.get("tier") != args.tier:
        return False
    if args.year and str(item.get("y")) != str(args.year):
        return False
    if args.color and args.color not in (item.get("colors") or []):
        return False
    if args.journal:
        jl = args.journal.strip().lower()
        if item.get("jslug", "").lower() != jl and item.get("j", "").lower() != jl:
            return False
    if args.curated and not item.get("curated"):
        return False
    return True


def rank_key(item: dict[str, Any]) -> tuple[Any, ...]:
    date_digits = "".join(ch for ch in str(item.get("date") or "") if ch.isdigit())
    date_num = int(date_digits[:8]) if len(date_digits) >= 8 else int(item.get("y") or 0) * 10000
    return (
        0 if item.get("curated") else 1,
        TIER_RANK.get(str(item.get("tier") or ""), 9),
        0 if item.get("cap") else 1,
        -date_num,
        -int(item.get("cites") or 0),
        str(item.get("id") or ""),
    )


def search_curated(client: StaticClient, args: argparse.Namespace) -> tuple[str, list[dict[str, Any]]]:
    data = client.get_json("api/v1/curated.json")
    q_tokens = tokenize_query(args.q) if args.q else []
    hits: list[dict[str, Any]] = []
    for raw in data.get("items") or []:
        meta = raw.get("meta") or {}
        links = raw.get("links") or {}
        item = {
            "id": raw.get("id"),
            "sec": "hero",
            "fig": "Fig. 1",
            "j": meta.get("journal"),
            "jslug": str(meta.get("journal") or "").lower(),
            "fam": str(meta.get("journal") or "").lower(),
            "tier": meta.get("journal_tier"),
            "y": meta.get("year"),
            "date": str(meta.get("year")),
            "disc": meta.get("discipline"),
            "pat": meta.get("figure_type"),
            "cites": 0,
            "colors": [],
            "pal": ((raw.get("palette") or {}).get("roles") or {}).get("primary") or [],
            "tags": [],
            "title": meta.get("title"),
            "cap": (raw.get("reference") or {}).get("layout_notes") or "",
            "hd": links.get("image_hd"),
            "doi": links.get("doi"),
            "page": links.get("gallery_page"),
            "curated": True,
        }
        if not matches_filters(item, args):
            continue
        if q_tokens:
            blob = f"{item['title']} {item['cap']} {item['j']}".lower()
            if not all(t in blob for t in q_tokens):
                continue
        hits.append(item)
    return "curated", hits


def facet_paths_for_section(sec: str, args: argparse.Namespace) -> list[str]:
    if args.discipline and args.pattern:
        return [f"api/v1/search/facets/{sec}-disc-{args.discipline}-pat-{args.pattern}.json"]
    if args.discipline:
        return [f"api/v1/search/facets/{sec}-disc-{args.discipline}.json"]
    if args.pattern:
        return [f"api/v1/search/facets/{sec}-pat-{args.pattern}.json"]
    if args.color:
        return [f"api/v1/search/facets/{sec}-color-{args.color}.json"]
    if args.family:
        return [f"api/v1/search/facets/{sec}-fam-{args.family}.json"]
    return [
        f"api/v1/search/facets/{sec}-fam-nature.json",
        f"api/v1/search/facets/{sec}-fam-science.json",
        f"api/v1/search/facets/{sec}-fam-cell.json",
    ]


def search_facets(client: StaticClient, args: argparse.Namespace) -> tuple[str, list[dict[str, Any]]]:
    sections = ["hero", "results"] if args.section == "all" else [args.section]
    by_id: dict[str, dict[str, Any]] = {}
    for sec in sections:
        for path in facet_paths_for_section(sec, args):
            try:
                shard = client.get_json(path)
            except Exception:
                continue
            for it in shard.get("items") or []:
                if matches_filters(it, args):
                    by_id[it["id"]] = it
    hits = sorted(by_id.values(), key=rank_key)
    return "1-hop-facet", hits


def try_topic_shortcut(client: StaticClient, args: argparse.Namespace) -> tuple[str, list[dict[str, Any]]] | None:
    slug = normalize_slug(args.q)
    if not slug:
        return None
    topics_idx = client.get_json("api/v1/search/topics.json")
    available = {t["slug"] for t in (topics_idx.get("topics") or [])}
    if slug not in available:
        return None
    shard = client.get_json(f"api/v1/search/topics/{slug}.json")
    hits = [it for it in (shard.get("items") or []) if matches_filters(it, args)]
    return "1-hop-topic", sorted(hits, key=rank_key)


def search_inverted_index(client: StaticClient, args: argparse.Namespace) -> tuple[str, list[dict[str, Any]]]:
    tokens = tokenize_query(args.q)
    if not tokens:
        return search_facets(client, args)

    prefix_cache: dict[str, dict[str, Any]] = {}
    token_docs: dict[str, list[int]] = {}
    chunk_size = 200

    for tok in tokens:
        prefix = tok[:2]
        if prefix not in prefix_cache:
            try:
                prefix_cache[prefix] = client.get_json(f"api/v1/search/terms/{prefix}.json")
            except Exception:
                prefix_cache[prefix] = {"terms": {}}
        shard = prefix_cache[prefix]
        if shard.get("chunk_size"):
            chunk_size = int(shard["chunk_size"])
        token_docs[tok] = list((shard.get("terms") or {}).get(tok) or [])

    doc_scores: Counter[int] = Counter()
    doc_best_rank: dict[int, int] = {}
    for tok, doc_ids in token_docs.items():
        for pos, did in enumerate(doc_ids):
            doc_scores[did] += 1
            if did not in doc_best_rank or pos < doc_best_rank[did]:
                doc_best_rank[did] = pos

    if not doc_scores:
        return "2-hop-inverted-index", []

    # Prefer documents matching ALL query tokens; fall back to OR if empty
    full_hits = [d for d, cnt in doc_scores.items() if cnt == len(tokens)]
    candidates = full_hits if full_hits else list(doc_scores.keys())
    candidates.sort(key=lambda d: (-doc_scores[d], doc_best_rank[d], d))

    # Fetch only chunks needed for top candidates (fetch extra buffer when filters apply)
    has_extra_filter = any(
        [args.section != "all", args.discipline, args.pattern, args.family, args.tier, args.year, args.color, args.journal, args.curated]
    )
    probe_limit = len(candidates) if has_extra_filter else min(len(candidates), max(args.limit * 2, 24))
    needed_ids = candidates[:probe_limit]
    chunks = sorted({d // chunk_size for d in needed_ids})

    docs_map: dict[int, dict[str, Any]] = {}
    for c in chunks:
        try:
            chunk_data = client.get_json(f"api/v1/search/docs/{c:02d}.json")
        except Exception:
            continue
        for it in chunk_data.get("items") or []:
            docs_map[int(it["doc"])] = it

    hits: list[dict[str, Any]] = []
    for d in needed_ids:
        it = docs_map.get(d)
        if it and matches_filters(it, args):
            hits.append(it)
    hits.sort(key=lambda it: (-doc_scores[int(it["doc"])], rank_key(it)))
    return "2-hop-inverted-index", hits


def main() -> int:
    parser = argparse.ArgumentParser(description="Search CNS Paper Figure Gallery static Agent API")
    parser.add_argument("--q", default="", help="Keyword or topic query")
    parser.add_argument("--section", choices=["all", "hero", "results"], default="all")
    parser.add_argument("--discipline", default="")
    parser.add_argument("--pattern", default="")
    parser.add_argument("--family", default="")
    parser.add_argument("--tier", default="")
    parser.add_argument("--year", default="")
    parser.add_argument("--color", default="")
    parser.add_argument("--journal", default="")
    parser.add_argument("--curated", action="store_true")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    parser.add_argument("--remote", action="store_true", help="Fetch over HTTPS instead of local repo files")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args()

    limit = max(1, min(100, args.limit))
    client = StaticClient(remote=args.remote, base_url=args.base_url)

    if args.curated and not args.q and not any([args.discipline, args.pattern, args.color, args.family]):
        route, hits = search_curated(client, args)
    elif not args.q:
        route, hits = search_facets(client, args)
    else:
        topic_res = try_topic_shortcut(client, args)
        if topic_res is not None:
            route, hits = topic_res
        else:
            route, hits = search_inverted_index(client, args)

    selected = hits[:limit]
    payload = {
        "route": route,
        "remote": args.remote,
        "fetches": client.fetches,
        "total_matches": len(hits),
        "returned": len(selected),
        "items": selected,
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(
        f"[{route}] {len(selected)}/{len(hits)} matches "
        f"(fetches={len(client.fetches)}: {', '.join(client.fetches)})"
    )
    for i, it in enumerate(selected, 1):
        pal = " ".join(it.get("pal") or [])
        print(
            f"{i:2d}. [{it.get('sec')}] {it.get('j')} ({it.get('date') or it.get('y')}, {it.get('fig')}) "
            f"| {it.get('pat')} | {it.get('title')}"
        )
        print(f"    HD: {it.get('hd')}")
        if pal:
            print(f"    PAL: {pal}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
