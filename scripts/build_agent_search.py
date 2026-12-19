#!/usr/bin/env python3
"""Build static, LLM-friendly fast-search shards, manifest.json, and /llms.txt.

Produces (pure Python stdlib, deterministic UTF-8 LF output):
  - api/v1/search/facets/*.json   Tier A: 1-hop facet & cross-facet leaderboards
  - api/v1/search/topics.json     Tier B: curated topic index
  - api/v1/search/topics/*.json   Tier B: 1-hop balanced Hero+Result topic shards
  - api/v1/search/terms/*.json    Tier C: 2-letter prefix inverted index (top 24 docs/term)
  - api/v1/search/docs/*.json     Tier C: chunked compact document store (200 docs/chunk)
  - api/v1/manifest.json          Tier D: machine-readable API manifest (schema 1.1)
  - llms.txt                      Tier D: concise LLM auto-discovery guide at repo root

Existing api/v1/index.json, api/v1/curated.json, and api/v1/items/*.json (v1.0)
are left untouched for 100% backward compatibility.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any
from urllib.parse import quote

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_frontend_bundles as bfb  # noqa: E402

DATA_DIR = ROOT_DIR / "data"
API_V1_DIR = ROOT_DIR / "api" / "v1"
SEARCH_DIR = API_V1_DIR / "search"
MANIFEST_PATH = API_V1_DIR / "manifest.json"
LLMS_TXT_PATH = ROOT_DIR / "llms.txt"

DEFAULT_BASE_URL = "https://daydayup-xq.github.io/cns-paper-figure-gallery"
SCHEMA_VERSION = "1.1"
CHUNK_SIZE = 200
MAX_POSTINGS_PER_TERM = 24
MIN_TERM_DF = 5
FACET_LIMIT = 80
CROSS_FACET_LIMIT = 40
TOPIC_MIN_MATCHES = 3
TOPIC_MAX_TOTAL = 50
TOPIC_MAX_HERO = 30
TOPIC_MAX_RESULTS = 25

TIER_RANK = {"flagship": 0, "subjournal": 1, "oa-series": 2}
TOKEN_RE = re.compile(r"[a-z][a-z0-9-]{2,24}")

# Thorough English + academic prose stop-words (keeps domain nouns like cell,
# single, plot, curve, heatmap, map, bar, model, network, light, spin, etc.).
STOP_WORDS = {
    # Articles, conjunctions, prepositions, pronouns, determiners
    "the", "and", "for", "with", "from", "this", "that", "these", "those",
    "are", "was", "were", "been", "being", "have", "has", "had", "having",
    "can", "could", "may", "might", "will", "would", "shall", "should", "must",
    "here", "there", "where", "when", "which", "while", "whilst", "whereas",
    "however", "therefore", "thus", "hence", "yet", "still", "also", "too",
    "such", "both", "each", "every", "either", "neither", "other", "another",
    "into", "onto", "upon", "over", "under", "through", "throughout",
    "between", "among", "amongst", "across", "within", "without", "during",
    "before", "after", "above", "below", "about", "against", "toward",
    "towards", "along", "around", "beyond", "despite", "near", "off", "out",
    "whether", "whose", "whom", "how", "why", "what", "who", "all", "any",
    "some", "most", "more", "less", "many", "much", "few", "several", "only",
    "even", "just", "than", "then", "not", "nor", "but", "its", "our", "their",
    "your", "his", "her", "own", "very", "often", "already", "again", "once",
    "although", "though", "because", "since", "until", "unless", "further",
    "furthermore", "moreover", "nevertheless", "nonetheless", "otherwise",
    "instead", "rather", "overall", "together", "alone", "indeed", "namely",
    "especially", "particularly", "previously", "recently", "currently",
    "finally", "subsequently", "consequently", "respectively", "significantly",
    "largely", "mainly", "mostly", "nearly", "almost", "highly", "strongly",
    "widely", "rapidly", "directly", "indirectly", "specifically", "generally",
    "typically", "commonly", "actually", "effectively", "approximately",
    "roughly", "about", "well", "now", "hereby", "herein", "thereby",
    # Numbers & generic ordinals
    "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "hundred", "thousand", "million", "billion", "first", "second",
    "third", "fourth", "fifth", "half", "double", "triple", "zero",
    # Generic academic verbs / abstract filler
    "new", "novel", "using", "used", "use", "uses", "utilize", "utilized",
    "based", "via", "per", "non", "pre", "sub", "etc", "and-or",
    "show", "shows", "shown", "showed", "showing",
    "remain", "remains", "remained", "remaining",
    "demonstrate", "demonstrates", "demonstrated", "demonstrating",
    "reveal", "reveals", "revealed", "revealing",
    "suggest", "suggests", "suggested", "suggesting",
    "indicate", "indicates", "indicated", "indicating",
    "provide", "provides", "provided", "providing",
    "enable", "enables", "enabled", "enabling",
    "allow", "allows", "allowed", "allowing",
    "present", "presents", "presented", "presenting",
    "report", "reports", "reported", "reporting",
    "find", "finds", "found", "finding", "findings",
    "identify", "identifies", "identified", "identifying",
    "develop", "develops", "developed", "developing",
    "establish", "establishes", "established", "establishing",
    "propose", "proposes", "proposed", "proposing",
    "describe", "describes", "described", "describing",
    "observe", "observes", "observed", "observing",
    "perform", "performs", "performed", "performing",
    "measure", "measures", "measured", "measuring", "measurement", "measurements",
    "analyze", "analyse", "analyzed", "analysed", "analyzing", "analysis", "analyses",
    "obtain", "obtains", "obtained", "obtaining",
    "generate", "generates", "generated", "generating",
    "create", "creates", "created", "creating",
    "produce", "produces", "produced", "producing",
    "achieve", "achieves", "achieved", "achieving",
    "exhibit", "exhibits", "exhibited", "exhibiting",
    "display", "displays", "displayed", "displaying",
    "contain", "contains", "contained", "containing",
    "require", "requires", "required", "requiring",
    "induce", "induces", "induced", "inducing",
    "drive", "drives", "driven", "driving",
    "lead", "leads", "leading", "led",
    "make", "makes", "made", "making",
    "take", "takes", "taken", "taking",
    "give", "gives", "given", "giving",
    "see", "seen", "seem", "seems",
    "become", "becomes", "became",
    "appear", "appears", "appeared",
    "support", "supports", "supported", "supporting",
    "include", "includes", "included", "including",
    "represent", "represents", "represented", "representing",
    "illustrate", "illustrates", "illustrated", "illustrating",
    "depict", "depicts", "depicted", "depicting",
    "correspond", "corresponds", "corresponded", "corresponding",
    "accord", "according", "follow", "follows", "followed", "following",
    "compare", "compares", "compared", "comparing", "comparison", "comparisons",
    "associate", "associated", "relates", "related", "relating",
    "determine", "determines", "determined", "determining",
    "investigate", "investigates", "investigated", "investigating",
    "evaluate", "evaluates", "evaluated", "evaluating",
    "examine", "examines", "examined", "examining",
    "explore", "explores", "explored", "exploring",
    "understand", "understanding", "understood",
    "improve", "improves", "improved", "improving",
    "increase", "increases", "increased", "increasing",
    "decrease", "decreases", "decreased", "decreasing",
    "reduce", "reduces", "reduced", "reducing",
    "enhance", "enhances", "enhanced", "enhancing",
    "promote", "promotes", "promoted", "promoting",
    "regulate", "regulates", "regulated", "regulating",
    "mediate", "mediates", "mediated", "mediating",
    "control", "controls", "controlled",
    "affect", "affects", "affected",
    "define", "defines", "defined",
    "predict", "predicts", "predicted",
    "capture", "captures", "captured",
    "combine", "combines", "combined",
    "apply", "applies", "applied",
    "assess", "assesses", "assessed",
    "characterize", "characterizes", "characterized",
    "highlight", "highlights", "highlighted",
    "confirm", "confirms", "confirmed",
    "consist", "consists", "consisted",
    "form", "forms", "formed",
    "play", "plays", "played",
    "act", "acts", "acted",
    "work", "works", "worked",
    "need", "needs", "needed",
    "lack", "lacks", "lacked",
    "able", "due", "like", "made", "same", "next", "last", "past",
    # Generic scholarly & figure-caption boilerplate
    "study", "studies", "studied", "result", "results", "data",
    "figure", "fig", "figs", "panel", "panels", "extended", "supplementary",
    "left", "right", "top", "bottom", "middle", "upper", "lower", "inset",
    "dashed", "dotted", "solid", "shaded", "arrow", "arrows", "arrowhead",
    "mean", "error", "std", "sem", "iqr", "value", "values", "level", "levels",
    "high", "low", "higher", "lower", "highest", "lowest",
    "large", "larger", "largest", "small", "smaller", "smallest",
    "long", "longer", "short", "shorter", "early", "earlier", "late", "later",
    "number", "numbers", "total", "type", "types", "part", "parts", "way", "ways",
    "case", "cases", "group", "groups", "sample", "samples",
    "range", "ranges", "rate", "rates", "size", "sizes", "state", "states",
    "different", "distinct", "similar", "common", "general", "specific",
    "various", "diverse", "broad", "wide", "major", "minor", "main",
    "key", "important", "critical", "essential", "potential", "significant",
    "role", "roles", "effect", "effects", "function", "functions", "process", "processes",
    "condition", "conditions", "feature", "features", "property", "properties",
    "approach", "approaches", "method", "methods", "technique", "techniques",
    "strategy", "strategies", "basis", "source", "sources", "factor", "factors",
    "order", "term", "terms", "point", "points", "line", "lines", "dots",
    "color", "colour", "colors", "colours", "colored", "coloured",
    "black", "white", "grey", "gray", "shaded", "bold", "open", "closed",
    "time", "year", "years", "day", "days", "week", "weeks", "month", "months",
    "hour", "hours", "min", "sec", "age", "aged",
    "human", "humans", "patient", "patients", "mice", "mouse", "animal", "animals",
    "multiple", "several", "across", "during", "individual", "overall",
    "representing", "corresponding", "indicated", "calculated", "normalized",
    "estimated", "tested", "treated", "measured", "significant", "significance",
    "representative", "independent", "experiments", "experiment", "experimental",
    "quantification", "quantitative", "qualitative", "summary", "overview",
    "schematic", "diagram", "illustration", "depicting", "showing",
    "doi", "pmc", "pmcid", "http", "https", "www", "com", "org", "edu", "gov",
    "html", "xml", "pdf", "png", "jpg", "jpeg", "svg", "url", "img",
    "nat", "sci", "rep", "commun", "adv", "lett", "res", "vol", "eds", "rev",
    "rev", "proc", "med", "biol", "chem", "phys", "eng", "acad", "univ",
    "stat", "box", "bars", "axis", "axes", "tick", "ticks",
    "test", "tests", "two-sided", "one-sided", "two-tailed", "one-tailed",
    "mann", "whitney", "student", "anova", "bonferroni", "fdr", "pval",
    "scale", "bars", "bar", "size", "length", "width", "height", "area",
    "center", "centre", "region", "regions", "site", "sites", "domain", "domains",
    "change", "changes", "changed", "shift", "shifts", "difference", "differences",
    "activity", "activities", "response", "responses", "expression", "target", "targets",
    "present", "presence", "absence", "known", "unknown", "possible",
    "however", "despite", "within", "whether", "without",
}

# Curated researcher topics & chart elements across all 6 disciplines.
# Each entry: (slug, label, list of regex patterns matched on lowercase text).
TOPIC_DEFS: list[tuple[str, str, list[str]]] = [
    # Chart types & visual methods
    ("umap", "UMAP / t-SNE Embedding", [r"\bumap\b", r"\bt-sne\b", r"\btsne\b"]),
    ("heatmap", "Heatmap Matrix", [r"\bheat\s*map", r"\bclustered matrix\b"]),
    ("volcano", "Volcano Plot", [r"\bvolcano plot", r"\bvolcano\b"]),
    ("survival", "Survival / Kaplan-Meier", [r"\bkaplan[- ]meier\b", r"\bsurvival curve", r"\boverall survival\b", r"\bprogression-free survival\b"]),
    ("roc", "ROC / AUC Curve", [r"\broc curve", r"\bauroc\b", r"\bauc\b"]),
    ("benchmark", "Benchmark & SOTA", [r"\bbenchmark", r"\bstate[- ]of[- ]the[- ]art\b", r"\bsota\b"]),
    ("ablation", "Ablation Study", [r"\bablation\b"]),
    ("confocal", "Confocal / Fluorescence", [r"\bconfocal\b", r"\bimmunofluorescen", r"\bfluorescence microscop"]),
    ("cryo-em", "Cryo-EM", [r"\bcryo-?em\b", r"\bcryoelectron\b", r"\bcryo-electron\b"]),
    ("tem-sem", "TEM / SEM / STEM", [r"\btem\b", r"\bsem\b", r"\bstem\b", r"\btransmission electron\b", r"\bscanning electron\b"]),
    ("spatial", "Spatial Omics / Atlas", [r"\bspatial transcriptom", r"\bspatial omics\b", r"\bspatial map", r"\bspatial atlas\b"]),
    ("spectra", "Spectra / Spectroscopy", [r"\bspectr(?:a|um|oscopy|oscopic)\b", r"\braman\b", r"\bnmr\b"]),
    ("xrd-xps", "XRD / XPS Characterization", [r"\bxrd\b", r"\bxps\b", r"\bx-ray diffraction\b", r"\bx-ray photoelectron\b"]),
    ("phase-diagram", "Phase Diagram", [r"\bphase diagram", r"\bphase transition"]),
    ("schematic", "Schematic / Concept Overview", [r"\bschematic\b", r"\bgraphical abstract\b", r"\bconceptual overview\b"]),
    ("pathway", "Pathway / Signaling", [r"\bpathway", r"\bsignalling\b", r"\bsignaling\b", r"\bmechanism of\b"]),
    ("microscopy", "Microscopy", [r"\bmicroscop(?:y|ic|e)\b", r"\bmicrograph"]),
    ("imaging", "Biomedical Imaging", [r"\bmri\b", r"\bpet\b", r"\btomography\b", r"\blive[- ]imaging\b", r"\bmultimodal imaging\b"]),
    ("network", "Network / Graph", [r"\bnetwork(?:s)?\b", r"\binteraction graph\b", r"\bconnectome\b"]),
    # Life sciences & biomedicine
    ("crispr", "CRISPR & Gene Editing", [r"\bcrispr\b", r"\bcas9\b", r"\bprime editing\b", r"\bbase editing\b", r"\bgene editing\b"]),
    ("single-cell", "Single-Cell Omics", [r"\bsingle[- ]cell\b", r"\bscrna-?seq\b", r"\bsn(?:rna|atac)-?seq\b"]),
    ("transcriptomics", "Transcriptomics / RNA-seq", [r"\btranscriptom", r"\brna-?seq\b"]),
    ("proteomics", "Proteomics", [r"\bproteom(?:e|ics|ic)\b"]),
    ("omics", "Multi-Omics", [r"\bmulti-?omics\b", r"\bomics\b"]),
    ("genomics", "Genomics & Variants", [r"\bgenom(?:e|ic|ics)\b", r"\bgwas\b", r"\bwhole-genome\b"]),
    ("epigenetics", "Epigenetics & Chromatin", [r"\bepigenet", r"\bchromatin\b", r"\bmethylation\b", r"\bhistone\b", r"\batac-?seq\b"]),
    ("protein", "Protein Science", [r"\bprotein(?:s)?\b"]),
    ("structure", "3D Structure", [r"\bcrystal structure\b", r"\bribbon\b", r"\batomic structure\b", r"\b3d structure\b", r"\bstructure of\b"]),
    ("enzyme", "Enzyme & Biocatalysis", [r"\benzym(?:e|es|atic)\b", r"\bbiocataly"]),
    ("membrane", "Membrane & Receptor", [r"\bmembrane\b", r"\bgpcrs?\b", r"\bion channel\b", r"\breceptor\b"]),
    ("cancer", "Cancer", [r"\bcancer(?:s)?\b", r"\boncolog", r"\bcarcinoma\b"]),
    ("tumor", "Tumor Microenvironment", [r"\btumou?r(?:s|igenesis|al)?\b"]),
    ("immune", "Immunology", [r"\bimmun(?:e|ity|otherapy|ology|ological)\b", r"\bcytokine\b"]),
    ("t-cell", "T Cells & CAR-T", [r"\bt[- ]cell(?:s)?\b", r"\bcar-t\b", r"\bcd4\+?\b", r"\bcd8\+?\b"]),
    ("antibody", "Antibody & Nanobody", [r"\bantibod(?:y|ies)\b", r"\bnanobod(?:y|ies)\b"]),
    ("vaccine", "Vaccine", [r"\bvaccin(?:e|es|ation)\b"]),
    ("virus", "Virology & Virus", [r"\bvirus(?:es)?\b", r"\bviral\b", r"\bsars-cov-2\b", r"\bhiv\b"]),
    ("rna", "RNA Biology", [r"\bmrna\b", r"\brna\b", r"\btrna\b", r"\bsplicing\b"]),
    ("dna", "DNA Repair & Replication", [r"\bdna\b"]),
    ("neuron", "Neurons & Circuits", [r"\bneuron(?:s|al)?\b", r"\bneural circuit"]),
    ("brain", "Brain & Neuroimaging", [r"\bbrain(?:s)?\b", r"\bhippocamp", r"\bamygdala\b"]),
    ("cortex", "Cortex & Cortical", [r"\bcortex\b", r"\bcortical\b", r"\bprefrontal\b"]),
    ("synapse", "Synapse & Plasticity", [r"\bsynap(?:se|ses|tic)\b"]),
    ("organoid", "Organoids", [r"\borganoid(?:s)?\b"]),
    ("stem-cell", "Stem Cells & Differentiation", [r"\bstem[- ]cell(?:s)?\b", r"\bipsc(?:s)?\b", r"\bpluripotent\b"]),
    ("microbiome", "Microbiome & Gut", [r"\bmicrobiom(?:e|es)\b", r"\bmicrobiota\b", r"\bgut\b"]),
    ("metabolism", "Metabolism & Metabolic", [r"\bmetabol(?:ism|ic|ite|ites|ome|omics)\b"]),
    ("mitochondria", "Mitochondria", [r"\bmitochondri(?:a|al|on)\b"]),
    ("clinical", "Clinical Trials & Cohorts", [r"\bclinical trial", r"\bcohort\b", r"\brandomized\b", r"\bbiomarker"]),
    ("aging", "Aging & Longevity", [r"\baging\b", r"\bageing\b", r"\blongevity\b", r"\bsenescence\b"]),
    ("plant", "Plant Science", [r"\bplant(?:s)?\b", r"\barabidopsis\b", r"\bcrop(?:s)?\b", r"\bphotosynthes"]),
    # Materials, chemistry & energy
    ("perovskite", "Perovskite", [r"\bperovskite(?:s)?\b"]),
    ("battery", "Battery & Storage", [r"\bbatter(?:y|ies)\b", r"\bcathode\b", r"\banode\b", r"\bsolid-state electrolyte\b"]),
    ("lithium", "Lithium / Li-ion", [r"\blithium\b", r"\bli-ion\b", r"\bli metal\b"]),
    ("solar", "Solar Cells", [r"\bsolar cell", r"\bsolar energy\b", r"\bsolar\b"]),
    ("photovoltaic", "Photovoltaics", [r"\bphotovoltaic(?:s)?\b"]),
    ("catalysis", "Catalysis & Catalysts", [r"\bcataly(?:sis|tic|st|sts)\b"]),
    ("electrocatalysis", "Electrocatalysis & HER/OER/CO2RR", [r"\belectrocataly", r"\boxygen evolution\b", r"\bhydrogen evolution\b", r"\bco2 reduction\b"]),
    ("carbon-capture", "Carbon Capture & CO2", [r"\bcarbon capture\b", r"\bco2 capture\b", r"\bdecarboniz", r"\bdirect air capture\b"]),
    ("mof", "MOF / COF Porous Materials", [r"\bmof(?:s)?\b", r"\bmetal[- ]organic framework", r"\bcovalent organic framework", r"\bcof(?:s)?\b"]),
    ("polymer", "Polymers & Elastomers", [r"\bpolymer(?:s|ic|ization)?\b", r"\belastomer"]),
    ("hydrogel", "Hydrogels", [r"\bhydrogel(?:s)?\b"]),
    ("nanoparticle", "Nanoparticles & Nanomaterials", [r"\bnanoparticle(?:s)?\b", r"\bnanomaterial(?:s)?\b", r"\bnanostructur"]),
    ("graphene", "Graphene & 2D Materials", [r"\bgraphene\b", r"\b2d material", r"\bvan der waals\b", r"\bmos2\b", r"\bmxene\b"]),
    ("ferroelectric", "Ferroelectric / Piezoelectric", [r"\bferroelectric", r"\bpiezoelectric"]),
    # Physics, optics & engineering
    ("quantum", "Quantum Computing & Physics", [r"\bquantum\b", r"\bqubit(?:s)?\b"]),
    ("photonics", "Photonics & Integrated Optics", [r"\bphotonic(?:s)?\b", r"\bwaveguide(?:s)?\b", r"\boptical\b"]),
    ("metasurface", "Metasurface & Metamaterials", [r"\bmetasurface(?:s)?\b", r"\bmetamaterial(?:s)?\b"]),
    ("laser", "Laser & Ultrafast Optics", [r"\blaser(?:s)?\b", r"\bfemtosecond\b", r"\bultrafast\b"]),
    ("superconductor", "Superconductivity", [r"\bsuperconduct"]),
    ("semiconductor", "Semiconductor & Transistors", [r"\bsemiconductor", r"\btransistor(?:s)?\b", r"\bcmos\b", r"\bchip(?:s)?\b"]),
    ("robot", "Robotics & Soft Robots", [r"\brobot(?:s|ic|ics)?\b", r"\bactuator(?:s)?\b", r"\bautonomous\b"]),
    # AI & computational science
    ("transformer", "Transformer & Attention", [r"\btransformer(?:s)?\b", r"\bself-attention\b"]),
    ("diffusion", "Diffusion & Generative Models", [r"\bdiffusion model", r"\bgenerative model", r"\bscore-based\b", r"\bflow matching\b", r"\bdenoising diffusion\b", r"\bdiffusion\b"]),
    ("llm", "LLMs & Language Models", [r"\blarge language model", r"\bllm(?:s)?\b", r"\bchatgpt\b", r"\bgpt-?4\b"]),
    ("foundation-model", "Foundation Models", [r"\bfoundation model(?:s)?\b", r"\bpretrained model", r"\bpre-trained model"]),
    ("alphafold", "AlphaFold & Protein AI", [r"\balphafold\b", r"\bprotein folding\b", r"\bprotein design\b", r"\brfdiffusion\b"]),
    ("neural-network", "Neural Networks & Deep Learning", [r"\bneural network(?:s)?\b", r"\bdeep learning\b", r"\bmachine learning\b", r"\bgraph neural\b"]),
    # Earth, climate, space & society
    ("climate", "Climate Change & Modeling", [r"\bclimate\b", r"\bglobal warming\b", r"\bcarbon cycle\b", r"\bgreenhouse\b"]),
    ("ocean", "Ocean & Marine", [r"\bocean(?:s|ic)?\b", r"\bmarine\b", r"\bcoral\b"]),
    ("glacier", "Glacier & Cryosphere", [r"\bglacier(?:s)?\b", r"\bice sheet", r"\bpermafrost\b", r"\bcryosphere\b", r"\barctic\b"]),
    ("earthquake", "Earthquake & Geophysics", [r"\bearthquake(?:s)?\b", r"\bseismic\b", r"\bfault(?:s)?\b", r"\bvolcan(?:o|ic|oes)\b"]),
    ("astronomy", "Astronomy & Exoplanets", [r"\bastronom", r"\bexoplanet", r"\btelescope\b", r"\bjwst\b", r"\bastrophys"]),
    ("galaxy", "Galaxies & Cosmology", [r"\bgalax(?:y|ies)\b", r"\bblack hole", r"\bcosmolog", r"\bsupernova"]),
    ("water", "Water & Hydrology", [r"\bwater\b", r"\bhydrolog", r"\bdesalination\b", r"\bgroundwater\b", r"\bdrought\b"]),
    ("food", "Food & Agriculture", [r"\bfood\b", r"\bagricultur", r"\bnutrition\b", r"\byield(?:s)?\b"]),
    ("urban", "Urban & Cities", [r"\burban\b", r"\bcit(?:y|ies)\b", r"\btransport\b", r"\bmobility\b"]),
    ("mental-health", "Mental Health & Psychiatry", [r"\bmental health\b", r"\bdepression\b", r"\banxiety\b", r"\bpsychiatr", r"\bschizophren"]),
    ("behavior", "Behavior & Cognition", [r"\bbehaviou?r(?:al|s)?\b", r"\bcogniti(?:on|ve)\b", r"\bdecision-making\b", r"\bsocial\b"]),
]


def trim_cap(caption: str, limit: int = 160) -> str:
    txt = " ".join(str(caption or "").split())
    if len(txt) <= limit:
        return txt
    cut = txt[: limit - 1].rsplit(" ", 1)[0]
    if len(cut) < limit // 2:
        cut = txt[: limit - 1]
    return cut + "…"


def write_compact_json(path: Path, payload: Any) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")
    return len(text.encode("utf-8"))


def write_pretty_json(path: Path, payload: Any) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")
    return len(text.encode("utf-8"))


def clear_stale_json(directory: Path) -> None:
    if not directory.exists():
        return
    for p in directory.glob("*.json"):
        p.unlink()


def extract_color_ids(mask: int, color_families: list[dict[str, Any]]) -> list[str]:
    return [cf["id"] for cf in color_families if mask & int(cf["mask"])]


def tokenize_text(text: str) -> set[str]:
    out: set[str] = set()
    for raw in TOKEN_RE.findall(text.lower()):
        tok = raw.strip("-")
        if len(tok) < 3 or not tok[0].isalpha():
            continue
        if tok not in STOP_WORDS:
            out.add(tok)
        if "-" in tok:
            for part in tok.split("-"):
                if len(part) >= 3 and part[0].isalpha() and part not in STOP_WORDS:
                    out.add(part)
    return out


def build_hit(
    doc_id: int,
    fig: dict[str, Any],
    sec: str,
    color_families: list[dict[str, Any]],
    base_url: str,
) -> tuple[dict[str, Any], int, tuple[Any, ...], str]:
    fid = fig["id"]
    encoded_id = quote(fid, safe="")
    pc = fig.get("palette_curated")
    is_curated = isinstance(pc, dict) and pc.get("status") == "verified"

    if is_curated:
        roles = pc.get("roles") or {}
        raw_prim = [str(c).strip().upper() for c in (roles.get("primary") or []) if c]
        accent = str(roles.get("accent") or "").strip().upper()
        eff_pal = list(raw_prim) + ([accent] if accent else [])
        display_pal = list(raw_prim)
        if accent and accent not in display_pal:
            display_pal.append(accent)
        display_pal = display_pal[:6]
    else:
        eff_pal = [str(c).strip().upper() for c in (fig.get("palette") or []) if c]
        display_pal = eff_pal[:5]

    cmask = bfb.compute_color_mask(eff_pal)
    color_ids = extract_color_ids(cmask, color_families)

    caption_raw = " ".join(str(fig.get("caption") or "").split())
    cap_short = trim_cap(caption_raw, 160)
    date_num = bfb.parse_date_num(fig)
    fig_num = int(fig.get("fig_num") or (1 if sec == "hero" else 2))
    cites = int(fig.get("citations") or 0)
    tier = str(fig.get("tier") or "oa-series")
    elems = [str(x) for x in (fig.get("elements") or []) if x]

    hit: dict[str, Any] = {
        "doc": doc_id,
        "id": fid,
        "sec": sec,
        "fig": str(fig.get("figure_label") or ("Fig. 1" if sec == "hero" else f"Fig. {fig_num}")),
        "j": str(fig.get("journal_short") or fig.get("journal") or ""),
        "jslug": str(fig.get("journal_slug") or ""),
        "fam": str(fig.get("family") or ""),
        "tier": tier,
        "y": int(fig.get("year") or 0),
        "date": str(fig.get("pub_date") or fig.get("year") or ""),
        "disc": str(fig.get("discipline") or ""),
        "pat": str(fig.get("pattern") or ""),
        "cites": cites,
        "w": int(fig.get("w") or 0),
        "h": int(fig.get("h") or 0),
        "colors": color_ids,
        "pal": display_pal,
        "tags": elems,
        "title": str(fig.get("title") or ""),
        "cap": cap_short,
        "img": str(fig.get("image") or ""),
        "hd": str(fig.get("highres") or fig.get("image") or ""),
        "doi": str(fig.get("doi") or ""),
        "page": f"{base_url}/#fig={encoded_id}",
        "curated": is_curated,
    }
    if is_curated:
        hit["item_api"] = f"{base_url}/api/v1/items/{encoded_id}.json"
        hit["roles"] = pc.get("roles") or {}
        hit["layout_notes"] = str(pc.get("layout_notes") or "").strip()

    rank_key = (
        0 if is_curated else 1,
        TIER_RANK.get(tier, 9),
        0 if caption_raw else 1,
        -date_num,
        -cites,
        fig_num,
        fid,
    )
    search_blob = " ".join(
        [
            hit["title"],
            caption_raw[:240],
            " ".join(elems),
            hit["j"],
        ]
    )
    return hit, cmask, rank_key, search_blob


def render_llms_txt(
    base_url: str,
    updated_at: str,
    counts: dict[str, int],
    journals_cfg: dict[str, Any],
    top_topics: list[dict[str, Any]],
) -> str:
    fam_ids = ", ".join(x["id"] for x in journals_cfg["families"])
    tier_ids = ", ".join(x["id"] for x in journals_cfg["tiers"])
    disc_ids = ", ".join(x["id"] for x in journals_cfg["disciplines"])
    hpat_ids = ", ".join(x["id"] for x in journals_cfg["patterns"])
    rpat_ids = ", ".join(x["id"] for x in journals_cfg["result_patterns"])
    col_ids = ", ".join(x["id"] for x in journals_cfg["color_families"])

    topic_lines = "\n".join(
        f"- [{t['slug']}]({t['url']}) ({t['total']} hits: {t['hero']} hero, {t['results']} results)"
        for t in top_topics[:30]
    )

    return f"""# CNS Paper Figure Gallery

> Curated, zero-auth static index of **{counts['total']:,} scientific figures** ({counts['hero']:,} Hero / Fig. 1 / Graphical Abstracts + {counts['results']:,} Experimental Result plates Fig. 2–4) from Cell, Nature, Science and 65 specialty sub-journals (2024–2026). Updated `{updated_at}`. All JSON endpoints are CORS-friendly static files on GitHub Pages.

## Quick Start for AI Agents

1. **Manifest (all URLs, counts, taxonomy)**: [{base_url}/api/v1/manifest.json]({base_url}/api/v1/manifest.json)
2. **Verified curated flagship palettes ({counts['curated']} items, roles + layout notes)**: [{base_url}/api/v1/curated.json]({base_url}/api/v1/curated.json)
3. **1-hop facet shards (top 40–80 ranked hits, <100 KB each)**:
   - Section + Discipline: `{base_url}/api/v1/search/facets/{{section}}-disc-{{discipline}}.json`
   - Section + Pattern: `{base_url}/api/v1/search/facets/{{section}}-pat-{{pattern}}.json`
   - Section + Color: `{base_url}/api/v1/search/facets/{{section}}-color-{{color}}.json`
   - Section + Family: `{base_url}/api/v1/search/facets/{{section}}-fam-{{family}}.json`
   - Cross (Section + Discipline + Pattern): `{base_url}/api/v1/search/facets/{{section}}-disc-{{discipline}}-pat-{{pattern}}.json`
4. **1-hop keyword/topic shards (balanced Hero + Results, <=50 hits)**: [{base_url}/api/v1/search/topics.json]({base_url}/api/v1/search/topics.json)
5. **2-hop arbitrary keyword lookup (all {counts['total']:,} figures, no JS needed)**:
   - Step 1: Fetch `{base_url}/api/v1/search/terms/{{term[:2]}}.json` -> get `terms[term]` (list of up to 24 ranked integer `doc` IDs).
   - Step 2: Fetch `{base_url}/api/v1/search/docs/{{doc // 200:02d}}.json` -> filter `items` where `item.doc` is in the matched IDs.
6. **Interactive / JS-browser search endpoint**: `{base_url}/agent.html?q=umap&section=all&limit=10&format=json` (supports `q`, `section`, `discipline`, `pattern`, `family`, `tier`, `year`, `color`, `journal`, `curated=1`, `limit`, `format=json`).

## Valid Enum IDs

- `section`: `hero`, `results`
- `family`: {fam_ids}
- `tier`: {tier_ids}
- `discipline`: {disc_ids}
- `hero pattern`: {hpat_ids}
- `result pattern`: {rpat_ids}
- `color`: {col_ids}

## Top 1-Hop Topic Shortcuts

{topic_lines}

## Minimal 2-Hop Python Lookup (stdlib only)

```python
import json, urllib.request
BASE = "{base_url}/api/v1/search"
get = lambda p: json.load(urllib.request.urlopen(f"{{BASE}}/{{p}}"))
term = "ferroelectric"
doc_ids = get(f"terms/{{term[:2]}}.json")["terms"].get(term, [])[:5]
chunks = {{d // 200 for d in doc_ids}}
docs = {{it["doc"]: it for c in chunks for it in get(f"docs/{{c:02d}}.json")["items"]}}
for d in doc_ids:
    print(docs[d]["j"], docs[d]["y"], docs[d]["fig"], docs[d]["hd"])
```

## Notes & Attribution

- Images link directly to official publisher CDNs (Springer Nature, Elsevier) and AWS Open Data `pmc-oa-opendata` with full DOI and source attribution. Use strictly for scholarly figure design and layout reference.
- Repository: https://github.com/daydayup-xq/cns-paper-figure-gallery
- Live Gallery: {base_url}/
"""


def build_search_index(base_url: str) -> dict[str, Any]:
    base_url = base_url.rstrip("/")
    journals_cfg = json.loads((DATA_DIR / "journals.json").read_text(encoding="utf-8"))
    hero_payload = json.loads((DATA_DIR / "figures.json").read_text(encoding="utf-8"))
    res_payload = json.loads((DATA_DIR / "result_figures.json").read_text(encoding="utf-8"))

    hero_figs = bfb.sort_figures(hero_payload.get("figures") or [])
    res_figs = bfb.sort_figures(res_payload.get("figures") or [])
    color_families = journals_cfg.get("color_families") or []

    updated_at = str((hero_payload.get("meta") or {}).get("updated_at") or "").strip()
    res_updated = str((res_payload.get("meta") or {}).get("updated_at") or "").strip()
    if res_updated > updated_at:
        updated_at = res_updated
    if not updated_at:
        updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Build unified hits with stable doc IDs: hero [0..H-1], results [H..H+R-1]
    hits: list[dict[str, Any]] = []
    rank_keys: list[tuple[Any, ...]] = []
    search_blobs: list[str] = []
    color_masks: list[int] = []

    hero_ids_set: set[str] = set()
    for fig in hero_figs:
        hero_ids_set.add(fig["id"])
        hit, cmask, rk, blob = build_hit(len(hits), fig, "hero", color_families, base_url)
        hits.append(hit)
        color_masks.append(cmask)
        rank_keys.append(rk)
        search_blobs.append(blob)

    linked_papers_set: set[str] = set()
    for fig in res_figs:
        pid = str(fig.get("paper_id") or "")
        if pid and pid in hero_ids_set:
            linked_papers_set.add(pid)
        hit, cmask, rk, blob = build_hit(len(hits), fig, "results", color_families, base_url)
        hits.append(hit)
        color_masks.append(cmask)
        rank_keys.append(rk)
        search_blobs.append(blob)

    curated_count = sum(1 for h in hits if h["curated"])
    hero_journals_count = len({h["jslug"] for h in hits if h["sec"] == "hero"})
    res_journals_count = len({h["jslug"] for h in hits if h["sec"] == "results"})

    # Prepare clean output subdirectories
    facets_dir = SEARCH_DIR / "facets"
    topics_dir = SEARCH_DIR / "topics"
    terms_dir = SEARCH_DIR / "terms"
    docs_dir = SEARCH_DIR / "docs"
    for d in (facets_dir, topics_dir, terms_dir, docs_dir):
        d.mkdir(parents=True, exist_ok=True)
        clear_stale_json(d)

    max_sizes: dict[str, int] = {"facets": 0, "topics": 0, "terms": 0, "docs": 0}
    total_bytes = 0
    file_counts = {"facets": 0, "topics": 0, "terms": 0, "docs": 0}

    # Global ordering of doc IDs by ranking priority
    ranked_docs = sorted(range(len(hits)), key=lambda d: rank_keys[d])

    # ---- Tier A: Facet & cross-facet leaderboards ----
    facet_buckets: dict[str, tuple[dict[str, str], int, list[int]]] = {}

    def add_to_bucket(name: str, flt: dict[str, str], cap: int, doc_id: int) -> None:
        entry = facet_buckets.get(name)
        if entry is None:
            facet_buckets[name] = (flt, cap, [doc_id])
        else:
            entry[2].append(doc_id)

    facet_counts_summary: dict[str, dict[str, dict[str, int]]] = {
        "hero": {"discipline": Counter(), "pattern": Counter(), "color": Counter(), "family": Counter()},
        "results": {"discipline": Counter(), "pattern": Counter(), "color": Counter(), "family": Counter()},
    }

    for doc_id in ranked_docs:
        h = hits[doc_id]
        sec, disc, pat, fam = h["sec"], h["disc"], h["pat"], h["fam"]
        facet_counts_summary[sec]["discipline"][disc] += 1
        facet_counts_summary[sec]["pattern"][pat] += 1
        facet_counts_summary[sec]["family"][fam] += 1
        add_to_bucket(f"{sec}-disc-{disc}", {"section": sec, "discipline": disc}, FACET_LIMIT, doc_id)
        add_to_bucket(f"{sec}-pat-{pat}", {"section": sec, "pattern": pat}, FACET_LIMIT, doc_id)
        add_to_bucket(f"{sec}-fam-{fam}", {"section": sec, "family": fam}, FACET_LIMIT, doc_id)
        add_to_bucket(
            f"{sec}-disc-{disc}-pat-{pat}",
            {"section": sec, "discipline": disc, "pattern": pat},
            CROSS_FACET_LIMIT,
            doc_id,
        )
        for cid in h["colors"]:
            facet_counts_summary[sec]["color"][cid] += 1
            add_to_bucket(f"{sec}-color-{cid}", {"section": sec, "color": cid}, FACET_LIMIT, doc_id)

    for name in sorted(facet_buckets):
        flt, cap, doc_list = facet_buckets[name]
        selected = [hits[d] for d in doc_list[:cap]]
        sz = write_compact_json(
            facets_dir / f"{name}.json",
            {
                "schema_version": SCHEMA_VERSION,
                "shard": f"facets/{name}.json",
                "filters": flt,
                "total_matches": len(doc_list),
                "returned": len(selected),
                "items": selected,
            },
        )
        file_counts["facets"] += 1
        total_bytes += sz
        max_sizes["facets"] = max(max_sizes["facets"], sz)

    # Convert Counters in facet_counts_summary to plain sorted dicts
    facet_counts_out = {
        sec: {k: dict(sorted(v.items())) for k, v in mapping.items()}
        for sec, mapping in facet_counts_summary.items()
    }

    # ---- Tier B: Curated topic & chart-element shortcuts ----
    compiled_topics = [
        (slug, label, [re.compile(pat) for pat in pats])
        for slug, label, pats in TOPIC_DEFS
    ]
    topic_entries: list[dict[str, Any]] = []
    # Match on lowercase title + full caption (already truncated to 240 in blob) + elements
    lower_blobs = [b.lower() for b in search_blobs]
    for slug, label, regexes in compiled_topics:
        hero_matches: list[int] = []
        res_matches: list[int] = []
        for doc_id in ranked_docs:
            lb = lower_blobs[doc_id]
            if any(rx.search(lb) for rx in regexes):
                if hits[doc_id]["sec"] == "hero":
                    hero_matches.append(doc_id)
                else:
                    res_matches.append(doc_id)
        tot = len(hero_matches) + len(res_matches)
        if tot < TOPIC_MIN_MATCHES:
            continue

        h_take = min(len(hero_matches), TOPIC_MAX_HERO)
        r_take = min(len(res_matches), TOPIC_MAX_RESULTS)
        if h_take + r_take > TOPIC_MAX_TOTAL:
            h_take = TOPIC_MAX_TOTAL - r_take
        picked_ids = sorted(hero_matches[:h_take] + res_matches[:r_take], key=lambda d: rank_keys[d])
        picked_items = [hits[d] for d in picked_ids]

        sz = write_compact_json(
            topics_dir / f"{slug}.json",
            {
                "schema_version": SCHEMA_VERSION,
                "shard": f"topics/{slug}.json",
                "topic": slug,
                "label": label,
                "total_matches": tot,
                "hero_matches": len(hero_matches),
                "result_matches": len(res_matches),
                "returned": len(picked_items),
                "items": picked_items,
            },
        )
        file_counts["topics"] += 1
        total_bytes += sz
        max_sizes["topics"] = max(max_sizes["topics"], sz)

        topic_entries.append(
            {
                "slug": slug,
                "label": label,
                "total": tot,
                "hero": len(hero_matches),
                "results": len(res_matches),
                "url": f"{base_url}/api/v1/search/topics/{slug}.json",
            }
        )

    topic_entries.sort(key=lambda x: (-x["total"], x["slug"]))
    topics_idx_bytes = write_compact_json(
        SEARCH_DIR / "topics.json",
        {
            "schema_version": SCHEMA_VERSION,
            "updated_at": updated_at,
            "count": len(topic_entries),
            "topics": topic_entries,
        },
    )
    total_bytes += topics_idx_bytes

    # ---- Tier C: 2-letter prefix inverted index + chunked doc store ----
    term_postings: dict[str, list[int]] = defaultdict(list)
    for doc_id in ranked_docs:
        for tok in tokenize_text(search_blobs[doc_id]):
            term_postings[tok].append(doc_id)

    prefix_buckets: dict[str, dict[str, list[int]]] = defaultdict(dict)
    indexed_terms = 0
    for term, doc_ids in term_postings.items():
        if len(doc_ids) < MIN_TERM_DF:
            continue
        prefix = term[:2]
        prefix_buckets[prefix][term] = doc_ids[:MAX_POSTINGS_PER_TERM]
        indexed_terms += 1

    doc_url_tpl = f"{base_url}/api/v1/search/docs/{{chunk:02d}}.json"
    for prefix in sorted(prefix_buckets):
        terms_map = dict(sorted(prefix_buckets[prefix].items()))
        sz = write_compact_json(
            terms_dir / f"{prefix}.json",
            {
                "schema_version": SCHEMA_VERSION,
                "prefix": prefix,
                "chunk_size": CHUNK_SIZE,
                "doc_url_template": doc_url_tpl,
                "terms": terms_map,
            },
        )
        file_counts["terms"] += 1
        total_bytes += sz
        max_sizes["terms"] = max(max_sizes["terms"], sz)

    num_chunks = (len(hits) + CHUNK_SIZE - 1) // CHUNK_SIZE
    for chunk_idx in range(num_chunks):
        start = chunk_idx * CHUNK_SIZE
        chunk_items = hits[start : start + CHUNK_SIZE]
        sz = write_compact_json(
            docs_dir / f"{chunk_idx:02d}.json",
            {
                "schema_version": SCHEMA_VERSION,
                "chunk": chunk_idx,
                "start_doc": start,
                "count": len(chunk_items),
                "items": chunk_items,
            },
        )
        file_counts["docs"] += 1
        total_bytes += sz
        max_sizes["docs"] = max(max_sizes["docs"], sz)

    # ---- Tier D: manifest.json + /llms.txt ----
    counts_obj = {
        "total": len(hits),
        "hero": len(hero_figs),
        "results": len(res_figs),
        "curated": curated_count,
        "linked_papers": len(linked_papers_set),
        "hero_journals": hero_journals_count,
        "result_journals": res_journals_count,
    }
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "updated_at": updated_at,
        "base_url": base_url,
        "name": "CNS Paper Figure Gallery",
        "description": "Static zero-auth fast-search API for Cell, Nature, Science Hero (Fig. 1 / GA) and Experimental Result (Fig. 2–4) figures.",
        "counts": counts_obj,
        "endpoints": {
            "llms_txt": f"{base_url}/llms.txt",
            "manifest": f"{base_url}/api/v1/manifest.json",
            "agent_page": f"{base_url}/agent.html",
            "agent_json_template": f"{base_url}/agent.html?q={{query}}&section=all&limit=12&format=json",
            "curated_index": f"{base_url}/api/v1/index.json",
            "curated_full": f"{base_url}/api/v1/curated.json",
            "curated_item_template": f"{base_url}/api/v1/items/{{id}}.json",
            "topics_index": f"{base_url}/api/v1/search/topics.json",
            "topic_template": f"{base_url}/api/v1/search/topics/{{slug}}.json",
            "terms_template": f"{base_url}/api/v1/search/terms/{{prefix2}}.json",
            "docs_template": doc_url_tpl,
            "docs_chunk_size": CHUNK_SIZE,
            "docs_chunk_count": num_chunks,
            "max_postings_per_term": MAX_POSTINGS_PER_TERM,
            "indexed_terms": indexed_terms,
        },
        "taxonomy": {
            "sections": ["hero", "results"],
            "families": [x["id"] for x in journals_cfg["families"]],
            "tiers": [x["id"] for x in journals_cfg["tiers"]],
            "disciplines": [x["id"] for x in journals_cfg["disciplines"]],
            "hero_patterns": [x["id"] for x in journals_cfg["patterns"]],
            "result_patterns": [x["id"] for x in journals_cfg["result_patterns"]],
            "color_families": [
                {"id": cf["id"], "mask": int(cf["mask"]), "swatch": cf["swatch"]}
                for cf in color_families
            ],
        },
        "facet_url_templates": {
            "section_discipline": f"{base_url}/api/v1/search/facets/{{section}}-disc-{{discipline}}.json",
            "section_pattern": f"{base_url}/api/v1/search/facets/{{section}}-pat-{{pattern}}.json",
            "section_color": f"{base_url}/api/v1/search/facets/{{section}}-color-{{color}}.json",
            "section_family": f"{base_url}/api/v1/search/facets/{{section}}-fam-{{family}}.json",
            "section_disc_pattern": f"{base_url}/api/v1/search/facets/{{section}}-disc-{{discipline}}-pat-{{pattern}}.json",
        },
        "facet_counts": facet_counts_out,
        "facet_file_count": file_counts["facets"],
        "quick_start_steps": [
            "1. Need curated flagship palettes with semantic color roles? Fetch endpoints.curated_full.",
            "2. Filtering by section + discipline / pattern / color / family? Fetch the matching 1-hop JSON from facet_url_templates.",
            "3. Searching a common method or research topic (umap, crispr, perovskite, cryo-em, etc.)? Check top_topics or endpoints.topics_index for a 1-hop shard.",
            "4. Searching any arbitrary keyword across all figures without JS? Fetch terms/{term[:2]}.json -> look up up to 24 ranked doc IDs -> fetch docs/{doc//200:02d}.json.",
            "5. Using a JS-capable browser tool? Open endpoints.agent_page with ?q=...&section=all&limit=12&format=json.",
        ],
        "top_topics": [
            {"slug": t["slug"], "total": t["total"], "url": t["url"]}
            for t in topic_entries[:25]
        ],
    }

    manifest_bytes = write_pretty_json(MANIFEST_PATH, manifest)
    llms_text = render_llms_txt(base_url, updated_at, counts_obj, journals_cfg, topic_entries)
    LLMS_TXT_PATH.write_text(llms_text, encoding="utf-8", newline="\n")
    llms_bytes = len(llms_text.encode("utf-8"))

    return {
        "total_docs": len(hits),
        "hero": len(hero_figs),
        "results": len(res_figs),
        "curated": curated_count,
        "indexed_terms": indexed_terms,
        "topics": len(topic_entries),
        "file_counts": file_counts,
        "max_kb": {k: round(v / 1024, 1) for k, v in max_sizes.items()},
        "topics_index_kb": round(topics_idx_bytes / 1024, 1),
        "manifest_kb": round(manifest_bytes / 1024, 1),
        "llms_kb": round(llms_bytes / 1024, 1),
        "search_total_mb": round(total_bytes / (1024 * 1024), 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build static Agent fast-search shards, manifest.json, and llms.txt")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="Deployed GitHub Pages base URL")
    args = parser.parse_args()

    stats = build_search_index(args.base_url)
    print(
        f"Built Agent fast-search index: docs={stats['total_docs']} "
        f"(hero={stats['hero']}, results={stats['results']}, curated={stats['curated']})"
    )
    print(
        f"  facets={stats['file_counts']['facets']} (max {stats['max_kb']['facets']} KB), "
        f"topics={stats['topics']} (idx {stats['topics_index_kb']} KB, max {stats['max_kb']['topics']} KB)"
    )
    print(
        f"  terms={stats['file_counts']['terms']} shards / {stats['indexed_terms']} terms "
        f"(max {stats['max_kb']['terms']} KB), "
        f"docs={stats['file_counts']['docs']} chunks (max {stats['max_kb']['docs']} KB)"
    )
    print(
        f"  manifest.json={stats['manifest_kb']} KB, llms.txt={stats['llms_kb']} KB, "
        f"api/v1/search total={stats['search_total_mb']} MB"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
