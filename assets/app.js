(function () {
  "use strict";

  const BOOT = window.CNS_BOOT || {};
  const JOURNALS = BOOT.journals || [];
  const LICENSES = BOOT.licenses || [];
  const FAMILIES = BOOT.families || ["cell", "nature", "science"];
  const TIERS = BOOT.tiers || ["flagship", "subjournal", "oa-series"];
  const DISCIPLINES = BOOT.disciplines || ["bio-med", "phys-eng", "energy-env", "mat-chem", "ai-comp", "inter-soc"];
  const HERO_PATS = BOOT.heroPats || ["graphical-abstract", "mechanism", "pipeline", "multipanel", "characterization"];
  const RESULT_PATS = BOOT.resultPats || [
    "quantitative-benchmark",
    "omics-matrix",
    "imaging-characterization",
    "structural-molecular",
    "spatial-system",
    "mechanism-validation",
  ];
  const COLOR_FAMILIES = BOOT.colorFamilies || [];
  const CURATED_RAW = BOOT.curatedItems || [];
  const PAPER_RESULT_COUNTS = BOOT.paperResultCounts || {};

  const NATURE_THUMB_PREFIX = "https://media.springernature.com/lw685/springer-static/image/art%3A";
  const NATURE_FULL_PREFIX = "https://media.springernature.com/full/springer-static/image/art%3A";
  const CELL_PREFIX = "https://ars.els-cdn.com/content/image/1-s2.0-";
  const PMC_PREFIX = "https://pmc-oa-opendata.s3.amazonaws.com/";

  const PAGE_SIZE = 40;
  const LAYOUT_MODES = ["masonry", "grid", "compact"];
  const PUBLIC_API_BASE = "https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1";
  const JOURNAL_SORT_ORDER = { Nature: 0, Science: 1, Cell: 2 };

  let masonryCols = [];
  let masonryHeights = [];
  let currentColCount = 0;
  let scrollCheckScheduled = false;
  let searchTimer = null;
  let paperDoiMap = new Map();

  function safeLsGet(key, fallback) {
    try {
      const val = window.localStorage.getItem(key);
      return val !== null ? val : fallback;
    } catch {
      return fallback;
    }
  }

  function safeLsSet(key, val) {
    try {
      window.localStorage.setItem(key, val);
    } catch {
      // Ignore storage errors in strict privacy contexts
    }
  }

  function expandImageUrl(compact) {
    if (!compact) return "";
    if (compact.startsWith("N:")) return NATURE_THUMB_PREFIX + compact.slice(2);
    if (compact.startsWith("C:")) return CELL_PREFIX + compact.slice(2);
    if (compact.startsWith("P:")) return PMC_PREFIX + compact.slice(2);
    return compact;
  }

  function deriveHighresUrl(thumb) {
    if (!thumb) return "";
    if (thumb.startsWith(NATURE_THUMB_PREFIX)) return NATURE_FULL_PREFIX + thumb.slice(NATURE_THUMB_PREFIX.length);
    if (thumb.startsWith(CELL_PREFIX) && thumb.endsWith(".jpg") && !thumb.endsWith("_lrg.jpg")) {
      return thumb.slice(0, -4) + "_lrg.jpg";
    }
    return thumb;
  }

  function unpackPalette(hex30) {
    const s = String(hex30 || "");
    const out = [];
    for (let i = 0; i + 6 <= s.length && out.length < 5; i += 6) {
      out.push("#" + s.slice(i, i + 6));
    }
    return out;
  }

  function formatDateNum(dn) {
    const s = String(dn || "");
    if (s.length === 8) return `${s.slice(0, 4)}-${s.slice(4, 6)}-${s.slice(6, 8)}`;
    return s;
  }

  function unpackRow(row, sec) {
    const j = JOURNALS[row[1]] || ["unknown", "Unknown", "Unknown", 0, 0];
    const isRes = sec === "results";
    const pats = isRes ? RESULT_PATS : HERO_PATS;
    const patKey = pats[row[5]] || pats[0];
    const thumb = expandImageUrl(row[13]);
    const overrideIdx = isRes ? 22 : 20;
    const highres = (row.length > overrideIdx && row[overrideIdx]) ? row[overrideIdx] : deriveHighresUrl(thumb);
    const doi = row[9] || "";
    const pmcid = row[10] || "";
    const authorsStr = row[8] || "";
    const curatedIdx = !isRes ? row[19] : -1;
    const curatedRef = curatedIdx >= 0 && CURATED_RAW[curatedIdx] ? CURATED_RAW[curatedIdx].palette_curated : null;
    const figNum = isRes ? (row[19] || 2) : 1;
    const elementsStr = isRes ? (row[20] || "") : "";
    const paperId = isRes ? (row[21] || "") : row[0];

    return {
      id: row[0],
      sec,
      journal_slug: j[0],
      journal: j[1],
      journal_short: j[2],
      family: FAMILIES[j[3]] || "nature",
      tier: TIERS[j[4]] || "flagship",
      tierNum: j[4],
      year: row[2],
      dateNum: row[3],
      pub_date: formatDateNum(row[3]),
      discipline: DISCIPLINES[row[4]] || "bio-med",
      pattern: patKey,
      figure_label: row[6] || (isRes ? `Fig. ${figNum}` : "Fig. 1"),
      title: row[7] || "",
      authorsStr,
      doi,
      pmcid,
      license: LICENSES[row[11]] || "OA",
      citations: row[12] || 0,
      image: thumb,
      highres,
      paper: doi ? `https://doi.org/${doi}` : "",
      pmc_url: pmcid ? `https://pmc.ncbi.nlm.nih.gov/articles/${pmcid}/` : "",
      palette: unpackPalette(row[16]),
      colorMask: row[17] || 0,
      caption: row[18] || "",
      w: row[14] || 1200,
      h: row[15] || 800,
      fig_num: figNum,
      elementsStr,
      elements: elementsStr ? elementsStr.split(" ") : [],
      paper_id: paperId,
      palette_curated: curatedRef,
      _s: null,
    };
  }

  function unpackRows(rows, sec) {
    if (!Array.isArray(rows)) return [];
    const len = rows.length;
    const out = new Array(len);
    for (let i = 0; i < len; i++) {
      out[i] = unpackRow(rows[i], sec);
    }
    return out;
  }

  function getSearchText(fig) {
    if (fig._s === null) {
      fig._s = `${fig.title} ${fig.journal} ${fig.caption} ${fig.doi} ${fig.pmcid} ${fig.authorsStr} ${fig.elementsStr}`.toLowerCase();
    }
    return fig._s;
  }

  function loadSavedIds() {
    try {
      const raw = JSON.parse(safeLsGet("cns_saved_ids", "[]"));
      return Array.isArray(raw) ? raw.filter((x) => typeof x === "string") : [];
    } catch {
      return [];
    }
  }

  const savedSet = new Set(loadSavedIds());
  let savedOrder = Array.from(savedSet);

  function persistSaved() {
    savedOrder = savedOrder.filter((id) => savedSet.has(id));
    safeLsSet("cns_saved_ids", JSON.stringify(savedOrder.slice(0, 250)));
    updateSavedBadge();
  }

  const dataStore = {
    hero: {
      loadedFull: false,
      loading: false,
      items: unpackRows(BOOT.initialHeroRows, "hero"),
      byId: new Map(),
      waiters: [],
    },
    results: {
      loadedFull: false,
      loading: false,
      items: unpackRows(BOOT.initialResultRows, "results"),
      byId: new Map(),
      waiters: [],
    },
  };

  function rebuildIndexes() {
    const newPaperMap = new Map();
    ["hero", "results"].forEach((sec) => {
      const ds = dataStore[sec];
      ds.byId = new Map();
      for (let i = 0; i < ds.items.length; i++) {
        const fig = ds.items[i];
        ds.byId.set(fig.id, fig);
        if (fig.doi) {
          const dk = fig.doi.toLowerCase();
          let arr = newPaperMap.get(dk);
          if (!arr) {
            arr = [];
            newPaperMap.set(dk, arr);
          }
          arr.push(fig);
        }
      }
    });
    paperDoiMap = newPaperMap;
  }
  rebuildIndexes();

  function detectInitialLang() {
    try {
      const qp = new URLSearchParams(window.location.search).get("lang");
      if (qp === "en" || qp === "zh") return qp;
    } catch (_) {}
    const saved = safeLsGet("cns_lang", "") || safeLsGet("ncs_lang", "");
    if (saved === "en" || saved === "zh") return saved;
    try {
      const langs =
        Array.isArray(navigator.languages) && navigator.languages.length
          ? navigator.languages
          : [navigator.language || ""];
      const primary = String(langs[0] || "").toLowerCase();
      if (primary.startsWith("zh")) return "zh";
      if (primary) return "en";
    } catch (_) {}
    return "zh";
  }

  const savedLayout = safeLsGet("cns_layout", "") || safeLsGet("ncs_layout", "");
  const state = {
    lang: detectInitialLang(),
    theme: safeLsGet("cns_theme", "") || safeLsGet("ncs_theme", "") || "light",
    layout: LAYOUT_MODES.includes(savedLayout) ? savedLayout : "masonry",
    filtersCollapsed: safeLsGet("cns_filters_collapsed", "0") === "1",
    section: "hero",
    q: "",
    family: "all",
    tier: "all",
    year: "all",
    discipline: "all",
    pattern: "all",
    color: "all",
    journal: "all",
    sort: "tier",
    shuffleSeed: 1,
    pmFilter: "all",
    renderedCount: 0,
    filtered: [],
    lbIndex: -1,
    lbActiveFig: null,
  };

  const els = {
    gallery: document.getElementById("gallery"),
    sentinel: document.getElementById("sentinel"),
    endHint: document.getElementById("end-hint"),
    empty: document.getElementById("empty"),
    sectionTabs: document.getElementById("section-tabs"),
    secCntHero: document.getElementById("sec-cnt-hero"),
    secCntResults: document.getElementById("sec-cnt-results"),
    sectionHint: document.getElementById("section-hint"),
    shuffleBtn: document.getElementById("shuffle-btn"),
    search: document.getElementById("search"),
    clearSearch: document.getElementById("clear-search"),
    resultCount: document.getElementById("result-count"),
    activeFilterTags: document.getElementById("active-filter-tags"),
    sort: document.getElementById("sort"),
    journalFilter: document.getElementById("journal-filter"),
    viewSwitch: document.getElementById("view-switch"),
    densityToggle: document.getElementById("density-toggle"),
    densityLabel: document.getElementById("density-label"),
    toggleFiltersBtn: document.getElementById("toggle-filters-btn"),
    filterMatrix: document.getElementById("filter-matrix"),
    resetTop: document.getElementById("reset-top"),
    resetAll: document.getElementById("reset-all"),
    quickStatPills: document.querySelectorAll("#hero-stats .stat-pill"),
    statTotalLabel: document.getElementById("stat-total-label"),
    topicChips: document.querySelectorAll(".topic-chip"),
    colorChips: document.getElementById("color-chips"),
    familyChips: document.getElementById("family-chips"),
    tierChips: document.getElementById("tier-chips"),
    yearChips: document.getElementById("year-chips"),
    disciplineChips: document.getElementById("discipline-chips"),
    patternRowLabel: document.getElementById("pattern-row-label"),
    patternChips: document.getElementById("pattern-chips"),
    langToggle: document.getElementById("lang-toggle"),
    themeToggle: document.getElementById("theme-toggle"),
    paletteStudioBtn: document.getElementById("palette-studio-btn"),
    savedBoardBtn: document.getElementById("saved-board-btn"),
    savedCount: document.getElementById("saved-count"),
    supportBtn: document.getElementById("support-btn"),
    footerUpdated: document.getElementById("footer-updated"),
    footerLegendHeading: document.getElementById("footer-legend-heading"),
    footerLegendList: document.getElementById("footer-legend-list"),
    toast: document.getElementById("toast"),
    lb: document.getElementById("lightbox"),
    lbBackdrop: document.getElementById("lb-backdrop"),
    lbClose: document.getElementById("lb-close"),
    lbPrev: document.getElementById("lb-prev"),
    lbNext: document.getElementById("lb-next"),
    lbImgWrap: document.getElementById("lb-img-wrap"),
    lbImg: document.getElementById("lb-img"),
    lbZoom: document.getElementById("lb-zoom"),
    lbFamily: document.getElementById("lb-family"),
    lbTier: document.getElementById("lb-tier"),
    lbYear: document.getElementById("lb-year"),
    lbDiscipline: document.getElementById("lb-discipline"),
    lbPattern: document.getElementById("lb-pattern"),
    lbLicense: document.getElementById("lb-license"),
    lbTitle: document.getElementById("lb-title"),
    lbJournalMeta: document.getElementById("lb-journal-meta"),
    lbAuthors: document.getElementById("lb-authors"),
    lbPaperFigs: document.getElementById("lb-paper-figs"),
    lbPaperFigsList: document.getElementById("lb-paper-figs-list"),
    lbFigLabel: document.getElementById("lb-fig-label"),
    lbDims: document.getElementById("lb-dims"),
    lbCaption: document.getElementById("lb-caption"),
    lbPaletteTitle: document.getElementById("lb-palette-title"),
    lbPalette: document.getElementById("lb-palette"),
    lbLayoutNotes: document.getElementById("lb-layout-notes"),
    lbCopyPy: document.getElementById("lb-copy-py"),
    lbCopyR: document.getElementById("lb-copy-r"),
    lbCopyCss: document.getElementById("lb-copy-css"),
    lbSaveBtn: document.getElementById("lb-save-btn"),
    lbCopyPrompt: document.getElementById("lb-copy-prompt"),
    lbViewImage: document.getElementById("lb-view-image"),
    lbOpenPaper: document.getElementById("lb-open-paper"),
    lbOpenPmc: document.getElementById("lb-open-pmc"),
    lbAgentJson: document.getElementById("lb-agent-json"),
    lbCopyBib: document.getElementById("lb-copy-bib"),
    pm: document.getElementById("palette-modal"),
    pmBackdrop: document.getElementById("pm-backdrop"),
    pmClose: document.getElementById("pm-close"),
    pmFilters: document.getElementById("pm-filters"),
    pmCopyPrompt: document.getElementById("pm-copy-prompt"),
    pmCopyCuratedUrl: document.getElementById("pm-copy-curated-url"),
    pmCopyIndexUrl: document.getElementById("pm-copy-index-url"),
    pmGrid: document.getElementById("pm-grid"),
    bm: document.getElementById("saved-modal"),
    bmBackdrop: document.getElementById("bm-backdrop"),
    bmClose: document.getElementById("bm-close"),
    bmCount: document.getElementById("bm-count"),
    bmCopyLink: document.getElementById("bm-copy-link"),
    bmCopyPack: document.getElementById("bm-copy-pack"),
    bmClear: document.getElementById("bm-clear"),
    bmGrid: document.getElementById("bm-grid"),
    sm: document.getElementById("support-modal"),
    smBackdrop: document.getElementById("sm-backdrop"),
    smClose: document.getElementById("sm-close"),
  };

  function t(key) {
    const dict = (window.I18N && window.I18N[state.lang]) || {};
    return dict[key] || key;
  }

  function patLabel(sec, patKey) {
    return sec === "results" ? t(`rpat.${patKey}`) : t(`pat.${patKey}`);
  }

  const compactScreen = window.matchMedia("(max-width: 960px), (max-height: 540px)");
  const sheet = document.getElementById("filter-sheet");
  const mobileFilters = document.getElementById("mobile-filters");
  const menu = document.getElementById("mobile-menu");
  const header = document.querySelector(".hero-header");
  const toolbar = document.getElementById("top-filter-console");

  function setMenu(open) {
    header.classList.toggle("menu-open", open);
    menu.setAttribute("aria-expanded", String(open));
  }

  // Keep one set of filters, including their event handlers and selected values.
  const mobileSlots = [
    [els.journalFilter, ".sheet-body"],
    [document.querySelector(".controls-right"), ".sheet-body"],
    [els.shuffleBtn, ".sheet-body"],
    [document.getElementById("topic-row"), ".sheet-body"],
    [els.filterMatrix, ".sheet-body"],
    [document.querySelector(".controls-meta"), ".sheet-footer"],
    [els.lbZoom, ".lightbox-dialog"],
  ].map(([control, target]) => {
    const anchor = document.createComment("desktop position");
    control.before(anchor);
    return { control, anchor, target: document.querySelector(target) };
  });

  function syncViewport() {
    const mobile = compactScreen.matches;
    setMenu(false);
    if (sheet.hasAttribute("open")) closeSheet();
    for (const { control, anchor, target } of mobileSlots) {
      if (mobile) target.append(control);
      else anchor.after(control);
    }
    els.search.placeholder = t(mobile ? "mobile.search" : "search.ph");
    applyFiltersCollapseState();
    setImageZoom(false);
  }

  function hasActiveFilters() {
    return (
      state.family !== "all" ||
      state.tier !== "all" ||
      state.year !== "all" ||
      state.discipline !== "all" ||
      state.pattern !== "all" ||
      state.color !== "all" ||
      state.journal !== "all" ||
      Boolean(state.q.trim())
    );
  }

  function loadBundle(sec, cb) {
    const ds = dataStore[sec];
    if (!ds) return;
    if (ds.loadedFull) {
      if (cb) cb();
      return;
    }
    if (cb) ds.waiters.push(cb);
    if (ds.loading) return;
    ds.loading = true;
    const scr = document.createElement("script");
    const file = sec === "hero" ? "assets/hero-index.js" : "assets/results-index.js";
    scr.src = `${file}?v=${encodeURIComponent(BOOT.v || "20261208a")}`;
    scr.async = true;
    scr.onerror = () => {
      ds.loading = false;
      const ws = ds.waiters.splice(0, ds.waiters.length);
      ws.forEach((fn) => fn());
    };
    document.body.appendChild(scr);
  }

  window.__cnsOnBundle = function (bundleSec) {
    const ds = dataStore[bundleSec];
    if (!ds) return;
    const rawRows = bundleSec === "hero" ? window.CNS_HERO_ROWS : window.CNS_RESULT_ROWS;
    if (Array.isArray(rawRows)) {
      ds.items = unpackRows(rawRows, bundleSec);
      if (bundleSec === "hero") window.CNS_HERO_ROWS = null;
      else window.CNS_RESULT_ROWS = null;
    }
    ds.loadedFull = true;
    ds.loading = false;
    rebuildIndexes();
    updateSectionHeaderStats();

    const ws = ds.waiters.splice(0, ds.waiters.length);
    ws.forEach((fn) => fn());

    if (state.section === bundleSec) {
      buildJournalDropdown();
      // Zero-flash upgrade when still on default view; full re-filter otherwise
      if (!hasActiveFilters() && state.sort === "tier" && state.renderedCount <= ds.items.length) {
        state.filtered = ds.items;
        const total = ds.items.length;
        els.resultCount.textContent = t("showing")
          .replace("{n}", total.toLocaleString())
          .replace("{total}", total.toLocaleString());
        renderAllFilterChips();
        const more = state.renderedCount < total;
        els.sentinel.hidden = !more;
        if (!more && total > 0) {
          els.endHint.hidden = false;
          els.endHint.textContent = t("endHint").replace("{n}", total.toLocaleString());
        } else {
          els.endHint.hidden = true;
        }
        scheduleScrollCheck();
      } else {
        applyFilters(true);
      }
    }
    if (els.lb && !els.lb.hidden && state.lbActiveFig) {
      renderSamePaperBar(state.lbActiveFig);
    }
  };

  function isCurated(fig) {
    return Boolean(
      fig &&
      fig.palette_curated &&
      fig.palette_curated.status === "verified" &&
      fig.palette_curated.roles &&
      Array.isArray(fig.palette_curated.roles.primary) &&
      fig.palette_curated.roles.primary.length > 0
    );
  }

  function getCuratedSwatches(fig, includeBackground) {
    if (!isCurated(fig)) return [];
    const roles = fig.palette_curated.roles;
    const accentUpper = roles.accent ? String(roles.accent).toUpperCase() : "";
    const swatches = [];
    const seen = new Set();

    (roles.primary || []).forEach((hex) => {
      const norm = String(hex).toUpperCase();
      if (!norm || seen.has(norm)) return;
      seen.add(norm);
      const isAccentAlso = Boolean(accentUpper && norm === accentUpper);
      swatches.push({
        hex: norm,
        role: "primary",
        roleLabel: isAccentAlso
          ? `${t("curated.role.primary")}·${t("curated.role.accent")}`
          : t("curated.role.primary"),
      });
    });

    if (accentUpper && !seen.has(accentUpper)) {
      seen.add(accentUpper);
      swatches.push({ hex: accentUpper, role: "accent", roleLabel: t("curated.role.accent") });
    }
    if (roles.neutral) {
      const neutralNorm = String(roles.neutral).toUpperCase();
      if (!seen.has(neutralNorm)) {
        seen.add(neutralNorm);
        swatches.push({ hex: neutralNorm, role: "neutral", roleLabel: t("curated.role.neutral") });
      }
    }
    if (includeBackground && roles.background) {
      swatches.push({
        hex: String(roles.background).toUpperCase(),
        role: "background",
        roleLabel: t("curated.role.background"),
      });
    }
    return swatches;
  }

  function getEffectivePaletteHexes(fig) {
    if (isCurated(fig)) return getCuratedSwatches(fig, false).map((s) => s.hex);
    return Array.isArray(fig && fig.palette) ? fig.palette : [];
  }

  function getAgentItemUrl(fig) {
    return `api/v1/items/${encodeURIComponent(fig.id)}.json`;
  }

  function getDeepLinkFigureId() {
    const h = window.location.hash || "";
    if (h.startsWith("#fig=")) {
      try {
        return decodeURIComponent(h.slice(5));
      } catch {
        return h.slice(5);
      }
    }
    const p = new URLSearchParams(window.location.search);
    return p.get("id") || "";
  }

  function showToast(msg) {
    if (!els.toast) return;
    els.toast.textContent = msg;
    els.toast.hidden = false;
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => {
      els.toast.hidden = true;
    }, 1800);
  }

  function copyText(text, label) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => showToast(t("copied") + (label || text)));
    } else {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast(t("copied") + (label || text));
    }
  }

  function updateSavedBadge() {
    if (!els.savedCount) return;
    const n = savedSet.size;
    els.savedCount.textContent = String(n);
    els.savedCount.hidden = n === 0;
  }

  function toggleSavedFigure(figId) {
    if (!figId) return false;
    let added = false;
    if (savedSet.has(figId)) {
      savedSet.delete(figId);
      savedOrder = savedOrder.filter((id) => id !== figId);
    } else {
      savedSet.add(figId);
      savedOrder.unshift(figId);
      added = true;
    }
    persistSaved();
    // Sync visible card star buttons + lightbox button cleanly
    els.gallery.querySelectorAll(`.card-save-btn[data-fid="${CSS.escape ? CSS.escape(figId) : figId}"]`).forEach((btn) => {
      btn.classList.toggle("saved", added);
      btn.textContent = added ? "★" : "☆";
    });
    if (state.lbActiveFig && state.lbActiveFig.id === figId && els.lbSaveBtn) {
      els.lbSaveBtn.classList.toggle("saved", added);
      els.lbSaveBtn.textContent = added ? t("lb.saveAdded") : t("lb.saveAdd");
    }
    return added;
  }

  function applyTheme() {
    document.documentElement.setAttribute("data-theme", state.theme);
    if (els.themeToggle) els.themeToggle.textContent = state.theme === "dark" ? "☀️" : "🌙";
  }

  function applyLayout() {
    if (state.layout === "grid") els.gallery.className = "grid-view";
    else if (state.layout === "compact") els.gallery.className = "compact-view";
    else els.gallery.className = "masonry";

    if (els.densityLabel) els.densityLabel.textContent = t(`layout.${state.layout}`);
    if (els.viewSwitch) {
      els.viewSwitch.querySelectorAll(".view-tab").forEach((btn) => {
        btn.classList.toggle("active", btn.getAttribute("data-layout") === state.layout);
      });
    }
  }

  function applyFiltersCollapseState() {
    if (!els.filterMatrix || !els.toggleFiltersBtn) return;
    els.filterMatrix.hidden = !compactScreen.matches && state.filtersCollapsed;
    els.toggleFiltersBtn.setAttribute("aria-expanded", String(!state.filtersCollapsed));
    els.toggleFiltersBtn.textContent = state.filtersCollapsed
      ? t("btn.expandFilters")
      : t("btn.collapseFilters");
  }

  function renderFooterLegend() {
    if (!els.footerLegendHeading || !els.footerLegendList) return;
    if (state.section === "results") {
      els.footerLegendHeading.textContent = t("footer.legend.hResults");
      const keys = ["rlegend.quant", "rlegend.omics", "rlegend.img", "rlegend.struct", "rlegend.spatial", "rlegend.mech"];
      els.footerLegendList.innerHTML = keys.map((k) => `<li>${escapeHtml(t(k))}</li>`).join("");
    } else {
      els.footerLegendHeading.textContent = t("footer.legend.h");
      const keys = ["legend.ga", "legend.mech", "legend.pipe", "legend.multi", "legend.char"];
      els.footerLegendList.innerHTML = keys.map((k) => `<li>${escapeHtml(t(k))}</li>`).join("");
    }
  }

  function syncSectionUi() {
    if (els.sectionTabs) {
      els.sectionTabs.querySelectorAll(".section-tab").forEach((btn) => {
        const active = btn.getAttribute("data-section") === state.section;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-selected", String(active));
      });
    }
    if (els.sectionHint) {
      els.sectionHint.textContent = t(state.section === "results" ? "section.resultsHint" : "section.heroHint");
    }
    if (els.patternRowLabel) {
      els.patternRowLabel.textContent = t(state.section === "results" ? "fl.patternResults" : "fl.pattern");
    }
    if (els.statTotalLabel) {
      els.statTotalLabel.textContent = t(state.section === "results" ? "stat.totalResults" : "stat.total");
    }
    if (els.shuffleBtn) {
      els.shuffleBtn.classList.toggle("active", state.sort === "shuffle");
    }
    renderFooterLegend();
  }

  function applyTranslations() {
    document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      el.textContent = t(key);
    });
    document.querySelectorAll("[data-i18n-ph]").forEach((el) => {
      el.setAttribute("placeholder", t(el.getAttribute("data-i18n-ph")));
    });
    if (compactScreen.matches) els.search.placeholder = t("mobile.search");
    applyLayout();
    applyFiltersCollapseState();
    syncSectionUi();
    renderColorChips();
  }

  function readQueryParams() {
    const p = new URLSearchParams(window.location.search);
    if (p.get("section") === "results") state.section = "results";
    if (p.get("y")) state.year = p.get("y");
    if (p.get("family")) state.family = p.get("family");
    if (p.get("tier")) state.tier = p.get("tier");
    if (p.get("discipline")) state.discipline = p.get("discipline");
    if (p.get("pattern")) state.pattern = p.get("pattern");
    if (p.get("color")) state.color = p.get("color");
    if (p.get("journal")) state.journal = p.get("journal");
    if (p.get("q")) {
      state.q = p.get("q");
      els.search.value = state.q;
    }
    if (p.get("sort")) {
      state.sort = p.get("sort");
      els.sort.value = state.sort;
    }
    const savedParam = p.get("saved");
    if (savedParam) {
      savedParam.split(",").map((s) => s.trim()).filter(Boolean).forEach((id) => {
        if (!savedSet.has(id)) {
          savedSet.add(id);
          savedOrder.push(id);
        }
      });
      persistSaved();
      state._openSavedOnBoot = true;
    }
  }

  function syncQueryParams() {
    const p = new URLSearchParams();
    if (state.section !== "hero") p.set("section", state.section);
    if (state.year !== "all") p.set("y", state.year);
    if (state.family !== "all") p.set("family", state.family);
    if (state.tier !== "all") p.set("tier", state.tier);
    if (state.discipline !== "all") p.set("discipline", state.discipline);
    if (state.pattern !== "all") p.set("pattern", state.pattern);
    if (state.color !== "all") p.set("color", state.color);
    if (state.journal !== "all") p.set("journal", state.journal);
    if (state.q.trim()) p.set("q", state.q.trim());
    if (state.sort !== "tier") p.set("sort", state.sort);
    const qs = p.toString();
    const hash = window.location.hash || "";
    const nextUrl = qs ? `${window.location.pathname}?${qs}${hash}` : `${window.location.pathname}${hash}`;
    window.history.replaceState(null, "", nextUrl);
  }

  function getActiveBootCounts() {
    return state.section === "results" ? (BOOT.resultCounts || {}) : (BOOT.heroCounts || {});
  }

  function updateSectionHeaderStats() {
    const hTotal = dataStore.hero.loadedFull ? dataStore.hero.items.length : ((BOOT.heroCounts && BOOT.heroCounts.total) || dataStore.hero.items.length);
    const rTotal = dataStore.results.loadedFull ? dataStore.results.items.length : ((BOOT.resultCounts && BOOT.resultCounts.total) || dataStore.results.items.length);
    if (els.secCntHero) els.secCntHero.textContent = hTotal.toLocaleString();
    if (els.secCntResults) els.secCntResults.textContent = rTotal.toLocaleString();

    const ds = dataStore[state.section];
    let tot = 0, cell = 0, nat = 0, sci = 0, flag = 0;
    if (ds.loadedFull) {
      const items = ds.items;
      tot = items.length;
      for (let i = 0; i < tot; i++) {
        const f = items[i];
        if (f.family === "cell") cell++;
        else if (f.family === "nature") nat++;
        else if (f.family === "science") sci++;
        if (f.tier === "flagship") flag++;
      }
    } else {
      const c = getActiveBootCounts();
      tot = c.total || ds.items.length;
      cell = (c.family && c.family.cell) || 0;
      nat = (c.family && c.family.nature) || 0;
      sci = (c.family && c.family.science) || 0;
      flag = (c.tier && c.tier.flagship) || 0;
    }

    document.getElementById("stat-total").textContent = tot.toLocaleString();
    document.getElementById("stat-cell").textContent = cell.toLocaleString();
    document.getElementById("stat-nature").textContent = nat.toLocaleString();
    document.getElementById("stat-science").textContent = sci.toLocaleString();
    document.getElementById("stat-flagship").textContent = flag.toLocaleString();

    const upd = BOOT.meta && BOOT.meta.updated_at;
    if (upd && els.footerUpdated) {
      els.footerUpdated.textContent = upd.replace("T", " ").replace("Z", " UTC");
    }
  }

  function syncQuickPillsAndTopics() {
    els.quickStatPills.forEach((btn) => {
      const qFam = btn.getAttribute("data-quick-family");
      const qTier = btn.getAttribute("data-quick-tier");
      if (qFam) {
        if (qFam === "all") btn.classList.toggle("active", state.family === "all" && state.tier === "all");
        else btn.classList.toggle("active", state.family === qFam);
      } else if (qTier) {
        btn.classList.toggle("active", state.tier === qTier);
      }
    });

    const curQ = state.q.trim().toLowerCase();
    els.topicChips.forEach((chip) => {
      const topic = (chip.getAttribute("data-topic") || "").toLowerCase();
      chip.classList.toggle("active", Boolean(topic) && curQ === topic);
    });
  }

  function buildJournalDropdown() {
    const ds = dataStore[state.section];
    let entries = [];
    let total = 0;
    if (ds.loadedFull) {
      const counts = new Map();
      const names = new Map();
      ds.items.forEach((f) => {
        counts.set(f.journal_slug, (counts.get(f.journal_slug) || 0) + 1);
        names.set(f.journal_slug, f.journal);
      });
      total = ds.items.length;
      entries = Array.from(counts.entries())
        .sort((a, b) => b[1] - a[1])
        .map(([slug, cnt]) => [slug, names.get(slug), cnt]);
    } else {
      const bc = getActiveBootCounts();
      const jMap = bc.journals || {};
      const slugToTitle = new Map(JOURNALS.map((j) => [j[0], j[1]]));
      total = bc.total || ds.items.length;
      entries = Object.entries(jMap)
        .sort((a, b) => b[1] - a[1])
        .map(([slug, cnt]) => [slug, slugToTitle.get(slug) || slug, cnt]);
    }

    const frag = document.createDocumentFragment();
    const firstOpt = document.createElement("option");
    firstOpt.value = "all";
    firstOpt.textContent = `${t("allJournals")} (${total})`;
    frag.appendChild(firstOpt);

    entries.forEach(([slug, title, cnt]) => {
      const opt = document.createElement("option");
      opt.value = slug;
      opt.textContent = `${title} (${cnt})`;
      frag.appendChild(opt);
    });
    els.journalFilter.innerHTML = "";
    els.journalFilter.appendChild(frag);
    els.journalFilter.value = state.journal;
  }

  function renderColorChips() {
    if (!els.colorChips) return;
    els.colorChips.innerHTML = "";
    COLOR_FAMILIES.forEach((cf) => {
      const [cid, , swatch, nameEn, nameZh] = cf;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "color-chip" + (state.color === cid ? " active" : "");
      btn.style.background = swatch;
      btn.setAttribute("data-color", cid);
      const label = state.lang === "zh" ? nameZh : nameEn;
      btn.title = label;
      btn.setAttribute("aria-label", label);
      btn.addEventListener("click", () => {
        state.color = state.color === cid ? "all" : cid;
        applyFilters();
      });
      els.colorChips.appendChild(btn);
    });
  }

  function computeFacetCounts() {
    const ds = dataStore[state.section];
    if (!ds.loadedFull) {
      const c = getActiveBootCounts();
      return {
        total: c.total || ds.items.length,
        family: c.family || {},
        tier: c.tier || {},
        year: c.year || {},
        discipline: c.discipline || {},
        pattern: c.pattern || {},
      };
    }

    const items = ds.items;
    const tokens = state.q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const activeColorObj = COLOR_FAMILIES.find((cf) => cf[0] === state.color);
    const activeColorMask = activeColorObj ? activeColorObj[1] : 0;

    const famC = { cell: 0, nature: 0, science: 0 };
    const tierC = { flagship: 0, subjournal: 0, "oa-series": 0 };
    const yrC = {};
    const discC = {};
    const patC = {};
    let totalAllMatch = 0;

    for (let i = 0; i < items.length; i++) {
      const f = items[i];
      if (activeColorMask && !(f.colorMask & activeColorMask)) continue;
      if (state.journal !== "all" && f.journal_slug !== state.journal) continue;
      if (tokens.length) {
        const hay = getSearchText(f);
        let okQ = true;
        for (let k = 0; k < tokens.length; k++) {
          if (!hay.includes(tokens[k])) {
            okQ = false;
            break;
          }
        }
        if (!okQ) continue;
      }

      const mFam = state.family === "all" || f.family === state.family;
      const mTier = state.tier === "all" || f.tier === state.tier;
      const mYear = state.year === "all" || String(f.year) === String(state.year);
      const mDisc = state.discipline === "all" || f.discipline === state.discipline;
      const mPat = state.pattern === "all" || f.pattern === state.pattern;

      if (mTier && mYear && mDisc && mPat) famC[f.family] = (famC[f.family] || 0) + 1;
      if (mFam && mYear && mDisc && mPat) tierC[f.tier] = (tierC[f.tier] || 0) + 1;
      if (mFam && mTier && mDisc && mPat) yrC[String(f.year)] = (yrC[String(f.year)] || 0) + 1;
      if (mFam && mTier && mYear && mPat) discC[f.discipline] = (discC[f.discipline] || 0) + 1;
      if (mFam && mTier && mYear && mDisc) patC[f.pattern] = (patC[f.pattern] || 0) + 1;
      if (mFam && mTier && mYear && mDisc && mPat) totalAllMatch++;
    }

    return {
      total: totalAllMatch,
      family: famC,
      tier: tierC,
      year: yrC,
      discipline: discC,
      pattern: patC,
    };
  }

  function renderChipGroup(container, options, currentVal, onSelect) {
    container.innerHTML = "";
    const frag = document.createDocumentFragment();
    options.forEach((opt) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip" + (String(currentVal) === String(opt.value) ? " active" : "");
      btn.setAttribute("data-value", opt.value);
      btn.innerHTML = opt.count != null
        ? `<span>${opt.label}</span><span class="chip-cnt">${opt.count}</span>`
        : `<span>${opt.label}</span>`;
      btn.addEventListener("click", () => onSelect(opt.value));
      frag.appendChild(btn);
    });
    container.appendChild(frag);
  }

  function renderAllFilterChips() {
    const fc = computeFacetCounts();

    renderChipGroup(
      els.familyChips,
      [
        { value: "all", label: t("all"), count: (fc.family.cell || 0) + (fc.family.nature || 0) + (fc.family.science || 0) },
        { value: "cell", label: t("family.cell"), count: fc.family.cell || 0 },
        { value: "nature", label: t("family.nature"), count: fc.family.nature || 0 },
        { value: "science", label: t("family.science"), count: fc.family.science || 0 },
      ],
      state.family,
      (v) => { state.family = v; applyFilters(); }
    );

    renderChipGroup(
      els.tierChips,
      [
        { value: "all", label: t("all") },
        { value: "flagship", label: t("tier.flagship"), count: fc.tier.flagship || 0 },
        { value: "subjournal", label: t("tier.subjournal"), count: fc.tier.subjournal || 0 },
        { value: "oa-series", label: t("tier.oa-series"), count: fc.tier["oa-series"] || 0 },
      ],
      state.tier,
      (v) => { state.tier = v; applyFilters(); }
    );

    const yrsMeta = state.section === "results"
      ? (BOOT.meta && BOOT.meta.result_years)
      : (BOOT.meta && BOOT.meta.hero_years);
    const years = (yrsMeta && yrsMeta.length ? yrsMeta : [2026, 2025, 2024]).map(String);
    renderChipGroup(
      els.yearChips,
      [{ value: "all", label: t("all") }].concat(
        years.map((y) => ({ value: y, label: y, count: fc.year[y] || 0 }))
      ),
      state.year,
      (v) => { state.year = v; applyFilters(); }
    );

    renderChipGroup(
      els.disciplineChips,
      [{ value: "all", label: t("all") }].concat(
        DISCIPLINES.map((d) => ({ value: d, label: t(`disc.${d}`), count: fc.discipline[d] || 0 }))
      ),
      state.discipline,
      (v) => { state.discipline = v; applyFilters(); }
    );

    const pats = state.section === "results" ? RESULT_PATS : HERO_PATS;
    renderChipGroup(
      els.patternChips,
      [{ value: "all", label: t("all") }].concat(
        pats.map((p) => ({ value: p, label: patLabel(state.section, p), count: fc.pattern[p] || 0 }))
      ),
      state.pattern,
      (v) => { state.pattern = v; applyFilters(); }
    );
  }

  function renderActiveFilterTags() {
    if (!els.activeFilterTags) return;
    els.activeFilterTags.innerHTML = "";
    const active = [];
    if (state.family !== "all") active.push({ label: t(`family.${state.family}`), clear: () => { state.family = "all"; } });
    if (state.tier !== "all") active.push({ label: t(`tier.${state.tier}`), clear: () => { state.tier = "all"; } });
    if (state.year !== "all") active.push({ label: state.year, clear: () => { state.year = "all"; } });
    if (state.discipline !== "all") active.push({ label: t(`disc.${state.discipline}`), clear: () => { state.discipline = "all"; } });
    if (state.pattern !== "all") active.push({ label: patLabel(state.section, state.pattern), clear: () => { state.pattern = "all"; } });
    if (state.color !== "all") {
      const cf = COLOR_FAMILIES.find((c) => c[0] === state.color);
      if (cf) active.push({ label: state.lang === "zh" ? cf[4] : cf[3], clear: () => { state.color = "all"; } });
    }
    if (state.journal !== "all") {
      const opt = els.journalFilter.options[els.journalFilter.selectedIndex];
      const lbl = opt ? opt.textContent.replace(/\s*\(\d+\)$/, "") : state.journal;
      active.push({ label: lbl, clear: () => { state.journal = "all"; els.journalFilter.value = "all"; } });
    }
    if (state.q.trim()) {
      active.push({ label: `"${state.q.trim()}"`, clear: () => { state.q = ""; els.search.value = ""; } });
    }

    const frag = document.createDocumentFragment();
    active.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "active-tag";
      btn.innerHTML = `<span>${escapeHtml(item.label)}</span><span aria-hidden="true">×</span>`;
      btn.addEventListener("click", () => {
        item.clear();
        applyFilters();
      });
      frag.appendChild(btn);
    });
    els.activeFilterTags.appendChild(frag);
  }

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t0 = Math.imul(a ^ (a >>> 15), 1 | a);
      t0 = (t0 + Math.imul(t0 ^ (t0 >>> 7), 61 | t0)) ^ t0;
      return ((t0 ^ (t0 >>> 14)) >>> 0) / 4294967296;
    };
  }

  function shuffleArray(arr, seed) {
    const rnd = mulberry32(seed);
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(rnd() * (i + 1));
      const tmp = arr[i];
      arr[i] = arr[j];
      arr[j] = tmp;
    }
    return arr;
  }

  function getMasonryColumnCount() {
    const w = window.innerWidth;
    if (w <= 580) return 1;
    if (w <= 920) return 2;
    if (w <= 1320) return 3;
    return 4;
  }

  function resetGalleryContainer() {
    els.gallery.innerHTML = "";
    masonryCols = [];
    masonryHeights = [];
    if (state.layout === "masonry") {
      currentColCount = getMasonryColumnCount();
      for (let i = 0; i < currentColCount; i++) {
        const col = document.createElement("div");
        col.className = "masonry-col";
        els.gallery.appendChild(col);
        masonryCols.push(col);
        masonryHeights.push(0);
      }
    } else {
      currentColCount = 0;
    }
  }

  function applyFilters(preserveScroll) {
    const ds = dataStore[state.section];
    if (!ds.loadedFull) loadBundle(state.section);

    const tokens = state.q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const activeColorObj = COLOR_FAMILIES.find((cf) => cf[0] === state.color);
    const activeColorMask = activeColorObj ? activeColorObj[1] : 0;
    const activeFilters = hasActiveFilters();

    let list;
    if (!activeFilters) {
      list = state.sort === "tier" ? ds.items : ds.items.slice();
    } else {
      list = [];
      const src = ds.items;
      for (let i = 0; i < src.length; i++) {
        const f = src[i];
        if (state.family !== "all" && f.family !== state.family) continue;
        if (state.tier !== "all" && f.tier !== state.tier) continue;
        if (state.year !== "all" && String(f.year) !== String(state.year)) continue;
        if (state.discipline !== "all" && f.discipline !== state.discipline) continue;
        if (state.pattern !== "all" && f.pattern !== state.pattern) continue;
        if (activeColorMask && !(f.colorMask & activeColorMask)) continue;
        if (state.journal !== "all" && f.journal_slug !== state.journal) continue;
        if (tokens.length) {
          const hay = getSearchText(f);
          let ok = true;
          for (let k = 0; k < tokens.length; k++) {
            if (!hay.includes(tokens[k])) {
              ok = false;
              break;
            }
          }
          if (!ok) continue;
        }
        list.push(f);
      }
    }

    if (state.sort === "shuffle") {
      list = list === ds.items ? ds.items.slice() : list;
      shuffleArray(list, state.shuffleSeed);
    } else if (state.sort === "year") {
      list.sort((a, b) => (b.dateNum - a.dateNum) || (a.tierNum - b.tierNum) || (b.citations - a.citations));
    } else if (state.sort === "citations") {
      list.sort((a, b) => (b.citations - a.citations) || (b.dateNum - a.dateNum));
    } else if (state.sort === "title") {
      list.sort((a, b) => a.title.localeCompare(b.title));
    }
    // Note: state.sort === "tier" skips .sort() completely because bundles are pre-sorted!

    state.filtered = list;
    state.renderedCount = 0;

    els.resetTop.hidden = !activeFilters;
    mobileFilters.classList.toggle("active", activeFilters);
    els.clearSearch.hidden = !state.q;

    if (ds.loadedFull) {
      els.resultCount.textContent = t("showing")
        .replace("{n}", list.length.toLocaleString())
        .replace("{total}", ds.items.length.toLocaleString());
    } else {
      const bc = getActiveBootCounts();
      els.resultCount.textContent = `${(bc.total || ds.items.length).toLocaleString()} · ${t("showingLoading")}`;
    }

    syncSectionUi();
    renderColorChips();
    renderAllFilterChips();
    renderActiveFilterTags();
    syncQuickPillsAndTopics();
    syncQueryParams();

    if (!preserveScroll && !sheet.open) {
      if (compactScreen.matches && toolbar.getBoundingClientRect().top <= 0) {
        window.scrollTo(0, header.offsetHeight);
      } else if (!compactScreen.matches && window.scrollY > 360) {
        window.scrollTo(0, 0);
      }
    }

    resetGalleryContainer();
    els.empty.hidden = list.length > 0;
    els.endHint.hidden = true;
    renderNextBatch();
  }

  function createCard(fig, idx) {
    const card = document.createElement("article");
    card.className = "fig-card";

    const w = fig.w > 0 ? fig.w : 1200;
    const h = fig.h > 0 ? fig.h : 800;
    const flagshipPill = fig.tier === "flagship"
      ? `<span class="tier-star-pill" title="Flagship">★ Flagship</span>`
      : "";

    const firstAuthor = fig.authorsStr ? fig.authorsStr.split(",")[0].trim() : "";
    const hasMoreAuthors = fig.authorsStr && fig.authorsStr.includes(",");
    const bylineParts = [];
    if (firstAuthor) bylineParts.push(hasMoreAuthors ? `${firstAuthor} et al.` : firstAuthor);
    if (fig.doi) bylineParts.push(fig.doi);
    const byline = bylineParts.join(" · ");

    const dimsText = `${w}×${h}` + (fig.citations > 0 ? ` · Cited ${fig.citations}` : "");
    const isSaved = savedSet.has(fig.id);

    const curated = isCurated(fig);
    if (curated) card.setAttribute("data-curated", "1");

    const swatches = curated
      ? getCuratedSwatches(fig, false)
      : (fig.palette || []).map((hex) => ({ hex, roleLabel: "" }));
    const swatchesHtml = swatches
      .map((sw) => {
        const tip = sw.roleLabel ? `${sw.roleLabel} · ${sw.hex}` : sw.hex;
        return `<button class="swatch-segment" type="button" style="background:${sw.hex}" title="${escapeHtml(tip)}" data-hex="${sw.hex}" aria-label="Copy ${sw.hex}"></button>`;
      })
      .join("");

    const paletteHtml = curated
      ? `
      <div class="card-palette is-curated">
        <div class="curated-meta-row">
          <span class="curated-badge">${escapeHtml(t("curated.badge"))}</span>
          <a class="agent-json-link" href="${getAgentItemUrl(fig)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("curated.agentJson"))}</a>
        </div>
        <div class="card-palette-row">
          <div class="swatch-bar">${swatchesHtml}</div>
          <button class="card-py-btn" type="button" data-idx="${idx}" title="Copy Python palette">Py</button>
        </div>
      </div>`
      : `
      <div class="card-palette">
        <div class="swatch-bar">${swatchesHtml}</div>
        <button class="card-py-btn" type="button" data-idx="${idx}" title="Copy Python palette">Py</button>
      </div>`;

    let extraTagHtml = "";
    if (fig.sec === "hero" && PAPER_RESULT_COUNTS[fig.id]) {
      const cnt = PAPER_RESULT_COUNTS[fig.id];
      const lbl = state.lang === "zh" ? `📊 +${cnt} 结果图` : `📊 +${cnt} Results`;
      extraTagHtml = `<button type="button" class="mini-tag" data-open-paper-res="${escapeHtml(fig.doi)}">${lbl}</button>`;
    } else if (fig.sec === "results" && fig.elements && fig.elements.length) {
      extraTagHtml = fig.elements.slice(0, 2)
        .map((el) => `<button type="button" class="mini-tag" data-filter-elem="${escapeHtml(el)}">#${escapeHtml(el)}</button>`)
        .join("");
    }

    const eagerAttrs = idx < (compactScreen.matches ? 2 : 8) ? `loading="eager" fetchpriority="high"` : `loading="lazy"`;

    card.innerHTML = `
      <div class="card-header-bar">
        <span class="card-journal-pill" title="${escapeHtml(fig.journal)}">
          <span class="journal-bar bar-${fig.family}"></span>
          <span class="card-journal-name">${escapeHtml(fig.journal_short || fig.journal)}</span>
          <span class="card-year" title="${escapeHtml(fig.pub_date || String(fig.year))}">${escapeHtml(fig.pub_date ? fig.pub_date.slice(0, 7) : String(fig.year))}</span>
        </span>
        <span class="card-header-right">
          ${flagshipPill}
          <span class="fig-lbl-pill">${escapeHtml(fig.figure_label || "Fig. 1")}</span>
          <button type="button" class="card-save-btn${isSaved ? " saved" : ""}" data-fid="${escapeHtml(fig.id)}" title="${escapeHtml(isSaved ? t("lb.saveAdded") : t("lb.saveAdd"))}">${isSaved ? "★" : "☆"}</button>
        </span>
      </div>
      <div class="fig-thumb-wrap" data-open-idx="${idx}">
        <img src="${fig.image}" alt="${escapeHtml(fig.title)}" ${eagerAttrs} decoding="async" referrerpolicy="no-referrer" width="${w}" height="${h}" style="aspect-ratio: ${w} / ${h};" data-fallback-lbl="${escapeHtml(fig.journal + " · " + (fig.figure_label || "Fig. 1"))}">
        <span class="thumb-dims-pill">${escapeHtml(dimsText)}</span>
      </div>
      <div class="fig-body">
        <h3 class="fig-title" data-open-idx="${idx}" title="${escapeHtml(fig.title)}">${escapeHtml(fig.title)}</h3>
        ${byline ? `<div class="fig-byline" title="${escapeHtml(byline)}">${escapeHtml(byline)}</div>` : ""}
        <div class="fig-tags">
          <button type="button" class="mini-tag" data-filter-disc="${fig.discipline}">${escapeHtml(t("disc." + fig.discipline))}</button>
          <button type="button" class="mini-tag" data-filter-pat="${fig.pattern}">${escapeHtml(patLabel(fig.sec, fig.pattern))}</button>
          ${extraTagHtml}
        </div>
      </div>
      ${paletteHtml}
    `;

    return card;
  }

  function checkSentinelVisible() {
    if (state.renderedCount >= state.filtered.length || els.sentinel.hidden) return;
    const rect = els.sentinel.getBoundingClientRect();
    if (rect.top <= window.innerHeight + 480) {
      renderNextBatch();
    }
  }

  function scheduleScrollCheck() {
    if (scrollCheckScheduled) return;
    scrollCheckScheduled = true;
    requestAnimationFrame(() => {
      scrollCheckScheduled = false;
      checkSentinelVisible();
    });
  }

  function renderNextBatch() {
    if (state.renderedCount >= state.filtered.length) {
      els.sentinel.hidden = true;
      if (state.filtered.length > 0 && dataStore[state.section].loadedFull) {
        els.endHint.hidden = false;
        els.endHint.textContent = t("endHint").replace("{n}", state.filtered.length.toLocaleString());
      }
      return;
    }

    const end = Math.min(state.renderedCount + PAGE_SIZE, state.filtered.length);
    if (state.layout === "masonry") {
      if (!masonryCols.length) resetGalleryContainer();
      const frags = masonryCols.map(() => document.createDocumentFragment());
      for (let i = state.renderedCount; i < end; i++) {
        const fig = state.filtered[i];
        let minCol = 0;
        for (let c = 1; c < masonryHeights.length; c++) {
          if (masonryHeights[c] < masonryHeights[minCol]) minCol = c;
        }
        frags[minCol].appendChild(createCard(fig, i));
        const ratio = fig.w > 0 && fig.h > 0 ? Math.min(fig.h / fig.w, 1.5) : 0.7;
        masonryHeights[minCol] += ratio + 0.52;
      }
      frags.forEach((f, c) => masonryCols[c].appendChild(f));
    } else {
      const frag = document.createDocumentFragment();
      for (let i = state.renderedCount; i < end; i++) {
        frag.appendChild(createCard(state.filtered[i], i));
      }
      els.gallery.appendChild(frag);
    }

    state.renderedCount = end;

    const more = state.renderedCount < state.filtered.length;
    els.sentinel.hidden = !more;
    if (!more && state.filtered.length > 0 && dataStore[state.section].loadedFull) {
      els.endHint.hidden = false;
      els.endHint.textContent = t("endHint").replace("{n}", state.filtered.length.toLocaleString());
    } else if (more) {
      els.endHint.hidden = true;
      scheduleScrollCheck();
    }
  }

  function setLayoutMode(mode) {
    if (!LAYOUT_MODES.includes(mode)) return;
    state.layout = mode;
    safeLsSet("cns_layout", state.layout);
    applyLayout();
    const prevCount = state.renderedCount || PAGE_SIZE;
    state.renderedCount = 0;
    resetGalleryContainer();
    const target = Math.min(prevCount, state.filtered.length);
    while (state.renderedCount < target) {
      renderNextBatch();
    }
  }

  function switchSection(nextSec) {
    if (nextSec !== "hero" && nextSec !== "results") return;
    if (state.section === nextSec) return;
    state.section = nextSec;
    // Reset section-specific pattern filter when switching between Hero & Results
    state.pattern = "all";
    updateSectionHeaderStats();
    buildJournalDropdown();
    applyFilters();
    loadBundle(nextSec);
  }

  function preloadNeighbor(idx) {
    const f = state.filtered[idx];
    if (!f || !f.image) return;
    const im = new Image();
    im.referrerPolicy = "no-referrer";
    im.src = f.image;
  }

  function renderSamePaperBar(fig) {
    if (!els.lbPaperFigs || !els.lbPaperFigsList || !fig || !fig.doi) {
      if (els.lbPaperFigs) els.lbPaperFigs.hidden = true;
      return;
    }
    const list = (paperDoiMap.get(fig.doi.toLowerCase()) || []).slice().sort((a, b) => (a.fig_num - b.fig_num) || a.id.localeCompare(b.id));
    if (list.length <= 1) {
      els.lbPaperFigs.hidden = true;
      els.lbPaperFigsList.innerHTML = "";
      return;
    }
    els.lbPaperFigsList.innerHTML = "";
    list.forEach((pf) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "lb-paper-fig-pill" + (pf.id === fig.id ? " active" : "");
      btn.textContent = pf.figure_label || `Fig. ${pf.fig_num || 1}`;
      btn.addEventListener("click", () => {
        showFigureInLightbox(pf, state.lbIndex);
      });
      els.lbPaperFigsList.appendChild(btn);
    });
    els.lbPaperFigs.hidden = false;
  }

  function setImageZoom(zoomed) {
    els.lbImgWrap.classList.toggle("zoomed", zoomed);
    els.lbImgWrap.scrollTop = els.lbImgWrap.scrollLeft = 0;
    els.lbZoom.setAttribute("aria-pressed", String(zoomed));
    els.lbZoom.textContent = compactScreen.matches ? t(zoomed ? "mobile.fit" : "mobile.zoom") : "🔍 1:1";
  }

  function showFigureInLightbox(fig, idx) {
    if (!fig) return;
    state.lbIndex = typeof idx === "number" ? idx : -1;
    state.lbActiveFig = fig;

    setImageZoom(false);
    els.lbImgWrap.parentElement.scrollTop = 0;
    els.lbImg.referrerPolicy = "no-referrer";
    els.lbImg.src = fig.image;
    els.lbImg.alt = fig.title;
    if (fig.highres && fig.highres !== fig.image) {
      const hi = new Image();
      hi.referrerPolicy = "no-referrer";
      hi.onload = () => {
        if (state.lbActiveFig && state.lbActiveFig.id === fig.id) els.lbImg.src = fig.highres;
      };
      hi.onerror = () => {};
      hi.src = fig.highres;
    }

    els.lbFamily.className = `badge family-${fig.family}`;
    els.lbFamily.textContent = t(`family.${fig.family}`);
    els.lbTier.textContent = t(`tier.${fig.tier}`);
    els.lbYear.textContent = fig.year;
    els.lbDiscipline.textContent = t(`disc.${fig.discipline}`);
    els.lbPattern.textContent = patLabel(fig.sec, fig.pattern);
    els.lbLicense.textContent = fig.license || "OA";

    els.lbTitle.textContent = fig.title;
    els.lbJournalMeta.textContent = `${fig.journal} · ${fig.pub_date || fig.year} · Citations: ${fig.citations || 0} · ${fig.doi}`;
    els.lbAuthors.textContent = fig.authorsStr || "";
    els.lbFigLabel.textContent = fig.figure_label || "Fig. 1";
    els.lbDims.textContent = `${fig.w} × ${fig.h} px`;
    els.lbCaption.textContent = fig.caption || "(No caption text available)";

    if (els.lbSaveBtn) {
      const isSaved = savedSet.has(fig.id);
      els.lbSaveBtn.classList.toggle("saved", isSaved);
      els.lbSaveBtn.textContent = isSaved ? t("lb.saveAdded") : t("lb.saveAdd");
    }

    const curated = isCurated(fig);
    if (els.lbPaletteTitle) {
      els.lbPaletteTitle.textContent = curated ? t("curated.lbTitle") : t("lb.paletteTitle");
    }
    els.lbPalette.innerHTML = "";
    els.lbPalette.classList.toggle("is-curated", curated);
    if (curated) {
      getCuratedSwatches(fig, true).forEach((sw) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "lb-swatch";
        btn.innerHTML = `<span class="lb-swatch-color" style="background:${sw.hex}"></span><span class="lb-swatch-hex">${sw.hex}</span><span class="lb-swatch-role">${escapeHtml(sw.roleLabel)}</span>`;
        btn.addEventListener("click", () => copyText(sw.hex, sw.hex));
        els.lbPalette.appendChild(btn);
      });
      if (els.lbLayoutNotes) {
        const cbBadge = fig.palette_curated.colorblind_safe
          ? `<span class="cb-safe-pill">✓ ${escapeHtml(t("curated.cbSafe"))}</span>`
          : "";
        els.lbLayoutNotes.innerHTML = `
          <div class="lb-layout-head">
            <strong>${escapeHtml(t("curated.layoutLabel"))}</strong>
            ${cbBadge}
          </div>
          <p class="lb-layout-text">${escapeHtml(fig.palette_curated.layout_notes || "")}</p>
        `;
        els.lbLayoutNotes.hidden = false;
      }
      if (els.lbAgentJson) {
        els.lbAgentJson.hidden = false;
        els.lbAgentJson.href = getAgentItemUrl(fig);
      }
    } else {
      (fig.palette || []).forEach((hex) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "lb-swatch";
        btn.innerHTML = `<span class="lb-swatch-color" style="background:${hex}"></span><span class="lb-swatch-hex">${hex}</span>`;
        btn.addEventListener("click", () => copyText(hex, hex));
        els.lbPalette.appendChild(btn);
      });
      if (els.lbLayoutNotes) {
        els.lbLayoutNotes.hidden = true;
        els.lbLayoutNotes.innerHTML = "";
      }
      if (els.lbAgentJson) {
        els.lbAgentJson.hidden = true;
        els.lbAgentJson.removeAttribute("href");
      }
    }

    els.lbViewImage.href = fig.highres || fig.image;
    els.lbOpenPaper.href = fig.paper;
    if (fig.pmcid) {
      els.lbOpenPmc.hidden = false;
      els.lbOpenPmc.href = fig.pmc_url || `https://pmc.ncbi.nlm.nih.gov/articles/${fig.pmcid}/`;
    } else {
      els.lbOpenPmc.hidden = true;
    }

    // Load companion section lazily so Same-Paper switcher populates across Fig. 1 <-> Fig. 2-4
    renderSamePaperBar(fig);
    const companion = fig.sec === "hero" ? "results" : "hero";
    if (!dataStore[companion].loadedFull) {
      loadBundle(companion);
    }

    if (typeof idx === "number" && idx >= 0) {
      preloadNeighbor(idx + 1);
      preloadNeighbor(idx - 1);
    }

    els.lb.hidden = false;
    document.body.style.overflow = "hidden";
  }

  function openLightbox(idx) {
    if (idx < 0 || idx >= state.filtered.length) return;
    showFigureInLightbox(state.filtered[idx], idx);
  }

  function closeLightbox() {
    els.lb.hidden = true;
    state.lbIndex = -1;
    state.lbActiveFig = null;
    document.body.style.overflow = "";
    if (window.location.hash && window.location.hash.startsWith("#fig=")) {
      window.history.replaceState(null, "", window.location.pathname + window.location.search);
    }
  }

  function findFigureById(id) {
    if (!id) return null;
    return dataStore.hero.byId.get(id) || dataStore.results.byId.get(id) || null;
  }

  function openFigureById(targetId) {
    if (!targetId) return;
    const tryOpen = () => {
      if (state.lbActiveFig && state.lbActiveFig.id === targetId && !els.lb.hidden) {
        return true;
      }
      const idx = state.filtered.findIndex((f) => f.id === targetId);
      if (idx >= 0) {
        openLightbox(idx);
        return true;
      }
      const fig = findFigureById(targetId);
      if (fig) {
        showFigureInLightbox(fig, -1);
        return true;
      }
      return false;
    };

    if (tryOpen()) return;
    loadBundle("hero", tryOpen);
    loadBundle("results", tryOpen);
  }

  function openDeepLinkedFigure() {
    openFigureById(getDeepLinkFigureId());
  }

  function buildPythonSnippet(fig) {
    const pal = getEffectivePaletteHexes(fig);
    return [
      `# ${fig.journal} (${fig.pub_date || fig.year}) - ${fig.figure_label || "Fig. 1"} | ${fig.doi}`,
      `import matplotlib.pyplot as plt`,
      `import seaborn as sns`,
      `palette = ${JSON.stringify(pal)}`,
      `sns.set_theme(style="ticks", context="paper")`,
      `sns.set_palette(palette)`,
      `plt.rcParams["axes.spines.top"] = False`,
      `plt.rcParams["axes.spines.right"] = False`,
    ].join("\n");
  }

  function buildRSnippet(fig) {
    const pal = getEffectivePaletteHexes(fig);
    const vec = `c(${pal.map((c) => `"${c}"`).join(", ")})`;
    return [
      `# ${fig.journal} (${fig.pub_date || fig.year}) - ${fig.figure_label || "Fig. 1"} | ${fig.doi}`,
      `library(ggplot2)`,
      `palette <- ${vec}`,
      `scale_color_manual(values = palette)`,
      `scale_fill_manual(values = palette)`,
    ].join("\n");
  }

  function buildFigureReplicationPrompt(fig) {
    const pal = getEffectivePaletteHexes(fig);
    const roleHint = isCurated(fig)
      ? JSON.stringify(fig.palette_curated.roles)
      : JSON.stringify(pal);
    const notes = isCurated(fig) ? fig.palette_curated.layout_notes : (fig.caption || "");
    if (state.lang === "en") {
      return [
        `Please help me design a publication-grade scientific figure inspired by ${fig.journal} (${fig.pub_date || fig.year}, ${fig.figure_label || "Fig. 1"}):`,
        `- Visual paradigm: ${patLabel(fig.sec, fig.pattern)} | Discipline: ${t("disc." + fig.discipline)}`,
        `- Canvas size / aspect ratio: ${fig.w} x ${fig.h} px`,
        `- Color palette: ${roleHint}`,
        `- Reference HD image: ${fig.highres || fig.image}`,
        notes ? `- Reference notes: ${notes}` : "",
        `Keep multi-panel typography crisp (Arial/Helvetica, bold a/b/c panel labels), remove top/right spines, and provide complete matplotlib/ggplot2 code.`,
      ].filter(Boolean).join("\n");
    }
    return [
      `请参考这篇 ${fig.journal}（${fig.pub_date || fig.year} · ${fig.figure_label || "Fig. 1"}）顶刊大图为我设计科研绘图与完整代码：`,
      `- 视觉范式：${patLabel(fig.sec, fig.pattern)} ｜ 学科方向：${t("disc." + fig.discipline)}`,
      `- 构图画幅参考：${fig.w} × ${fig.h} px`,
      `- 推荐实测配色：${roleHint}`,
      `- 高清参考图：${fig.highres || fig.image}`,
      notes ? `- 图注与版式说明：${notes}` : "",
      `要求：严格使用上述配色、a/b/c 子图规范标注、无上/右冗余边框，并输出可直接运行的 matplotlib / ggplot2 代码。`,
    ].filter(Boolean).join("\n");
  }

  function getAllCuratedFigures() {
    return CURATED_RAW.map((raw) => {
      const found = dataStore.hero.byId.get(raw.id);
      if (found) return found;
      return Object.assign({}, raw, {
        sec: "hero",
        authorsStr: (raw.authors || []).join(", "),
        palette: raw.palette || [],
        palette_curated: raw.palette_curated,
      });
    }).sort((a, b) => {
      const ja = JOURNAL_SORT_ORDER[a.journal] ?? 99;
      const jb = JOURNAL_SORT_ORDER[b.journal] ?? 99;
      return ja - jb || b.year - a.year || a.id.localeCompare(b.id);
    });
  }

  function buildAgentImportPrompt() {
    const siteBase = PUBLIC_API_BASE.replace(/\/api\/v1$/, "");
    const hTotal = (BOOT.heroCounts && BOOT.heroCounts.total) || 0;
    const rTotal = (BOOT.resultCounts && BOOT.resultCounts.total) || 0;
    const totalStr = hTotal + rTotal > 0 ? (hTotal + rTotal).toLocaleString() : "13,000+";
    if (state.lang === "en") {
      return [
        `Search all ${totalStr} Cell/Nature/Science Hero & Experimental Result figures from the CNS Paper Figure Gallery static Agent API:`,
        `- LLM auto-discovery guide (1-hop & 2-hop recipes): ${siteBase}/llms.txt`,
        `- Machine-readable manifest (facets, topics, inverted index): ${PUBLIC_API_BASE}/manifest.json`,
        `- Topic shortcuts: ${PUBLIC_API_BASE}/search/topics.json`,
        `- Verified curated flagship palettes (roles + layout_notes): ${PUBLIC_API_BASE}/curated.json`,
        `- Interactive / JSON browser endpoint: ${siteBase}/agent.html?q=<keyword>&section=all&limit=10&format=json`,
        "Pick the closest reference plates (Hero Fig. 1 and/or Result Fig. 2-4), strictly follow palette roles and layout cues, and generate plotting code.",
      ].join("\n");
    }
    return [
      `请通过 CNS Paper Figure Gallery 静态 Agent 快速搜索接口检索全库 ${totalStr} 张 Cell/Nature/Science 主图与实验结果大图：`,
      `- AI 导航说明书（1 跳分面/主题与 2 跳倒排索引协议）：${siteBase}/llms.txt`,
      `- 结构化总清单（全部枚举与分片模板）：${PUBLIC_API_BASE}/manifest.json`,
      `- 热门科研主题 1 跳索引：${PUBLIC_API_BASE}/search/topics.json`,
      `- 已核对正刊精选色系（含语义角色与版式说明）：${PUBLIC_API_BASE}/curated.json`,
      `- 可交互 / JSON 搜索入口：${siteBase}/agent.html?q=<关键词>&section=all&limit=10&format=json`,
      "请结合我的研究方向与图表类型检索最匹配的参考大图，严格遵循配色角色与构图说明并输出绘图代码。",
    ].join("\n");
  }

  function renderPaletteStudioFilters(curatedAll) {
    if (!els.pmFilters) return;
    els.pmFilters.innerHTML = "";
    const counts = {
      all: curatedAll.length,
      Nature: curatedAll.filter((f) => f.journal === "Nature").length,
      Science: curatedAll.filter((f) => f.journal === "Science").length,
      Cell: curatedAll.filter((f) => f.journal === "Cell").length,
      "cb-safe": curatedAll.filter((f) => Boolean(f.palette_curated && f.palette_curated.colorblind_safe)).length,
    };
    const tabs = [
      { value: "all", label: t("pm.filterAll") },
      { value: "Nature", label: "Nature" },
      { value: "Science", label: "Science" },
      { value: "Cell", label: "Cell" },
      { value: "cb-safe", label: t("pm.filterCbSafe") },
    ];
    tabs.forEach((tab) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "pm-filter-chip" + (state.pmFilter === tab.value ? " active" : "");
      btn.setAttribute("data-pm-filter", tab.value);
      btn.innerHTML = `<span>${escapeHtml(tab.label)}</span><span class="chip-cnt">${counts[tab.value] || 0}</span>`;
      btn.addEventListener("click", () => {
        state.pmFilter = tab.value;
        renderPaletteStudioFilters(curatedAll);
        renderPaletteStudioCards(curatedAll);
      });
      els.pmFilters.appendChild(btn);
    });
  }

  function renderPaletteStudioCards(curatedAll) {
    els.pmGrid.innerHTML = "";
    const items = curatedAll.filter((fig) => {
      if (state.pmFilter === "cb-safe") return Boolean(fig.palette_curated && fig.palette_curated.colorblind_safe);
      if (state.pmFilter !== "all") return fig.journal === state.pmFilter;
      return true;
    });

    if (!items.length) {
      els.pmGrid.innerHTML = `<div class="pm-empty">${escapeHtml(t("pm.empty"))}</div>`;
      return;
    }

    items.forEach((fig) => {
      const card = document.createElement("div");
      card.className = "pm-card";
      const pal = getEffectivePaletteHexes(fig);
      const roleSwatches = getCuratedSwatches(fig, true);
      const roles = fig.palette_curated.roles || {};
      const cbPill = fig.palette_curated.colorblind_safe
        ? `<span class="cb-safe-pill">✓ ${escapeHtml(t("curated.cbSafe"))}</span>`
        : "";
      const swatchesHtml = roleSwatches
        .map(
          (sw) =>
            `<button type="button" class="pm-role-swatch" data-hex="${sw.hex}" title="${escapeHtml(sw.roleLabel)} · ${sw.hex}">
              <span class="pm-role-color" style="background:${sw.hex}"></span>
              <span class="pm-role-hex">${sw.hex}</span>
              <span class="pm-role-name">${escapeHtml(sw.roleLabel)}</span>
            </button>`
        )
        .join("");

      card.innerHTML = `
        <div class="pm-card-head">
          <div class="pm-card-journal">
            <span class="journal-bar bar-${fig.family}"></span>
            <strong>${escapeHtml(fig.journal)} · ${fig.year}</strong>
            <span class="pm-meta-pill">${escapeHtml(t("disc." + fig.discipline))}</span>
            <span class="pm-meta-pill">${escapeHtml(t("pat." + fig.pattern))}</span>
          </div>
          ${cbPill}
        </div>
        <div class="pm-card-body">
          <img class="pm-card-thumb" src="${fig.image}" alt="${escapeHtml(fig.title)}" loading="lazy" referrerpolicy="no-referrer">
          <div class="pm-card-info">
            <div class="pm-card-title" title="${escapeHtml(fig.title)}">${escapeHtml(fig.title)}</div>
            <p class="pm-card-notes">${escapeHtml(fig.palette_curated.layout_notes || "")}</p>
          </div>
        </div>
        <div class="pm-role-swatches">${swatchesHtml}</div>
        <div class="pm-card-actions">
          <div class="pm-export-group">
            <button class="mini-btn pm-copy-py" type="button">Python</button>
            <button class="mini-btn pm-copy-r" type="button">R</button>
            <button class="mini-btn pm-copy-css" type="button">CSS</button>
          </div>
          <div class="pm-export-group">
            <button class="mini-btn pm-copy-agent-url" type="button">${escapeHtml(t("pm.copyItemUrl"))}</button>
            <a class="mini-btn pm-json-link" href="${getAgentItemUrl(fig)}" target="_blank" rel="noopener noreferrer">JSON ↗</a>
            <button class="mini-btn pm-inspect-btn" type="button">${escapeHtml(t("pm.viewLightbox"))}</button>
          </div>
        </div>
      `;

      card.querySelectorAll(".pm-role-swatch").forEach((btn) => {
        btn.addEventListener("click", () => {
          const hex = btn.getAttribute("data-hex");
          copyText(hex, hex);
        });
      });
      card.querySelector(".pm-copy-py").addEventListener("click", () => copyText(`palette = ${JSON.stringify(pal)}`, "Python palette"));
      card.querySelector(".pm-copy-r").addEventListener("click", () => copyText(`palette <- c(${pal.map((c) => `"${c}"`).join(", ")})`, "R vector"));
      card.querySelector(".pm-copy-css").addEventListener("click", () => {
        const cssLines = [];
        (roles.primary || []).forEach((c, i) => cssLines.push(`--cns-primary-${i + 1}: ${String(c).toUpperCase()};`));
        if (roles.accent) cssLines.push(`--cns-accent: ${String(roles.accent).toUpperCase()};`);
        if (roles.neutral) cssLines.push(`--cns-neutral: ${String(roles.neutral).toUpperCase()};`);
        if (roles.background) cssLines.push(`--cns-bg: ${String(roles.background).toUpperCase()};`);
        copyText(cssLines.join("\n"), "CSS variables");
      });
      card.querySelector(".pm-copy-agent-url").addEventListener("click", () => {
        copyText(`${PUBLIC_API_BASE}/items/${encodeURIComponent(fig.id)}.json`, "Agent JSON URL");
      });
      const inspectHandler = () => {
        els.pm.hidden = true;
        openFigureById(fig.id);
      };
      card.querySelector(".pm-inspect-btn").addEventListener("click", inspectHandler);
      card.querySelector(".pm-card-thumb").addEventListener("click", inspectHandler);
      card.querySelector(".pm-card-title").addEventListener("click", inspectHandler);

      els.pmGrid.appendChild(card);
    });
  }

  function openPaletteStudio() {
    const curatedAll = getAllCuratedFigures();
    renderPaletteStudioFilters(curatedAll);
    renderPaletteStudioCards(curatedAll);
    els.pm.hidden = false;
  }

  function resolveSavedFigures() {
    const out = [];
    savedOrder.forEach((id) => {
      const f = findFigureById(id);
      if (f) out.push(f);
    });
    return out;
  }

  function renderSavedBoard() {
    if (!els.bmGrid || !els.bmCount) return;
    const figs = resolveSavedFigures();
    els.bmCount.textContent = t("bm.count").replace("{n}", String(savedSet.size));
    els.bmGrid.innerHTML = "";
    if (!figs.length) {
      els.bmGrid.innerHTML = `<div class="pm-empty">${escapeHtml(t("bm.empty"))}</div>`;
      return;
    }

    const frag = document.createDocumentFragment();
    figs.forEach((fig) => {
      const card = document.createElement("div");
      card.className = "bm-card";
      const pal = getEffectivePaletteHexes(fig);
      const swatchHtml = pal
        .map((c) => `<button class="swatch-segment" type="button" style="background:${c}" data-hex="${c}" title="${c}"></button>`)
        .join("");

      card.innerHTML = `
        <div class="bm-card-head">
          <span class="card-journal-pill">
            <span class="journal-bar bar-${fig.family}"></span>
            <span>${escapeHtml(fig.journal_short || fig.journal)} · ${escapeHtml(fig.figure_label || "Fig. 1")}</span>
          </span>
          <button type="button" class="mini-btn bm-remove-btn" data-remove-id="${escapeHtml(fig.id)}">${escapeHtml(t("bm.remove"))}</button>
        </div>
        <img class="bm-card-thumb" src="${fig.image}" alt="${escapeHtml(fig.title)}" loading="lazy" referrerpolicy="no-referrer">
        <div class="bm-card-title" title="${escapeHtml(fig.title)}">${escapeHtml(fig.title)}</div>
        <div class="swatch-bar">${swatchHtml}</div>
        <div class="bm-card-foot">
          <button type="button" class="mini-btn bm-py-btn">Python</button>
          <button type="button" class="mini-btn pm-inspect-btn">${escapeHtml(t("pm.viewLightbox"))}</button>
        </div>
      `;

      card.querySelectorAll(".swatch-segment").forEach((sw) => {
        sw.addEventListener("click", () => copyText(sw.getAttribute("data-hex"), sw.getAttribute("data-hex")));
      });
      card.querySelector(".bm-py-btn").addEventListener("click", () => copyText(buildPythonSnippet(fig), "Python code"));
      card.querySelector(".bm-remove-btn").addEventListener("click", () => {
        toggleSavedFigure(fig.id);
        renderSavedBoard();
      });
      const inspect = () => {
        els.bm.hidden = true;
        showFigureInLightbox(fig, -1);
      };
      card.querySelector(".bm-card-thumb").addEventListener("click", inspect);
      card.querySelector(".bm-card-title").addEventListener("click", inspect);
      card.querySelector(".pm-inspect-btn").addEventListener("click", inspect);
      frag.appendChild(card);
    });
    els.bmGrid.appendChild(frag);
  }

  function openSavedBoard() {
    if (!els.bm) return;
    renderSavedBoard();
    els.bm.hidden = false;
    loadBundle("hero", () => { if (!els.bm.hidden) renderSavedBoard(); });
    loadBundle("results", () => { if (!els.bm.hidden) renderSavedBoard(); });
  }

  function resetAll() {
    state.family = "all";
    state.tier = "all";
    state.year = "all";
    state.discipline = "all";
    state.pattern = "all";
    state.color = "all";
    state.journal = "all";
    state.q = "";
    els.search.value = "";
    els.journalFilter.value = "all";
    applyFilters();
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // Event delegation on #gallery (replaces hundreds of per-card listeners)
  els.gallery.addEventListener("click", (e) => {
    const saveBtn = e.target.closest(".card-save-btn");
    if (saveBtn) {
      e.stopPropagation();
      toggleSavedFigure(saveBtn.getAttribute("data-fid"));
      return;
    }

    const swatchBtn = e.target.closest(".swatch-segment");
    if (swatchBtn) {
      e.stopPropagation();
      const hex = swatchBtn.getAttribute("data-hex");
      copyText(hex, hex);
      return;
    }

    const pyBtn = e.target.closest(".card-py-btn");
    if (pyBtn) {
      e.stopPropagation();
      const idx = Number(pyBtn.getAttribute("data-idx"));
      const fig = state.filtered[idx];
      if (fig) copyText(`palette = ${JSON.stringify(getEffectivePaletteHexes(fig))}`, "Python palette");
      return;
    }

    const agentLink = e.target.closest(".agent-json-link");
    if (agentLink) {
      e.stopPropagation();
      return;
    }

    const discBtn = e.target.closest("[data-filter-disc]");
    if (discBtn) {
      e.stopPropagation();
      state.discipline = discBtn.getAttribute("data-filter-disc");
      applyFilters();
      return;
    }

    const patBtn = e.target.closest("[data-filter-pat]");
    if (patBtn) {
      e.stopPropagation();
      state.pattern = patBtn.getAttribute("data-filter-pat");
      applyFilters();
      return;
    }

    const elemBtn = e.target.closest("[data-filter-elem]");
    if (elemBtn) {
      e.stopPropagation();
      state.q = elemBtn.getAttribute("data-filter-elem");
      els.search.value = state.q;
      applyFilters();
      return;
    }

    const openResBtn = e.target.closest("[data-open-paper-res]");
    if (openResBtn) {
      e.stopPropagation();
      const doiKey = (openResBtn.getAttribute("data-open-paper-res") || "").toLowerCase();
      loadBundle("results", () => {
        const list = paperDoiMap.get(doiKey) || [];
        const resFig = list.find((f) => f.sec === "results") || list[0];
        if (resFig) showFigureInLightbox(resFig, -1);
      });
      return;
    }

    const openEl = e.target.closest("[data-open-idx]");
    if (openEl) {
      openLightbox(Number(openEl.getAttribute("data-open-idx")));
    }
  });

  // Delegated capture error fallback for gallery images
  els.gallery.addEventListener(
    "error",
    (e) => {
      const img = e.target;
      if (!img || img.tagName !== "IMG" || !img.isConnected) return;
      const idx = img.closest("[data-open-idx]")?.dataset.openIdx;
      const alternate = state.filtered[idx]?.highres;
      if (!img.dataset.original && alternate && alternate !== img.src) {
        img.dataset.original = img.src;
        img.src = alternate;
        return;
      }
      const fb = document.createElement("div");
      fb.className = "fig-img-fallback";
      fb.textContent = img.getAttribute("data-fallback-lbl") || "CNS Figure";
      const retry = document.createElement("button");
      retry.type = "button";
      retry.className = "mini-btn";
      retry.textContent = t("mobile.retry");
      retry.addEventListener("click", (event) => {
        event.stopPropagation();
        fb.replaceWith(img);
        img.src = img.dataset.original || img.src;
        delete img.dataset.original;
      });
      fb.append(retry);
      img.replaceWith(fb);
    },
    true
  );

  // Header & Console event wiring
  function closeSheet() {
    if (sheet.close) sheet.close();
    else {
      sheet.removeAttribute("open");
      mobileFilters.focus();
      sheet.dispatchEvent(new Event("close"));
    }
  }
  menu.addEventListener("click", () => setMenu(!header.classList.contains("menu-open")));
  mobileFilters.addEventListener("click", () => {
    if (sheet.showModal) sheet.showModal();
    else sheet.setAttribute("open", "");
    sheet.querySelector(".sheet-body").scrollTop = 0;
  });
  document.getElementById("sheet-close").addEventListener("click", closeSheet);
  document.getElementById("show-figures").addEventListener("click", closeSheet);
  sheet.addEventListener("click", (event) => {
    if (event.target === sheet) closeSheet();
  });
  sheet.addEventListener("close", () => {
    if (compactScreen.matches) window.scrollTo(0, header.offsetHeight);
  });
  if (compactScreen.addEventListener) compactScreen.addEventListener("change", syncViewport);
  else compactScreen.addListener(syncViewport);
  syncViewport();
  if (els.sectionTabs) {
    els.sectionTabs.querySelectorAll(".section-tab").forEach((btn) => {
      btn.addEventListener("click", () => switchSection(btn.getAttribute("data-section")));
    });
  }

  if (els.shuffleBtn) {
    els.shuffleBtn.addEventListener("click", () => {
      state.sort = "shuffle";
      state.shuffleSeed = (state.shuffleSeed + 1) | 0;
      if (els.sort) els.sort.value = "shuffle";
      applyFilters();
    });
  }

  els.quickStatPills.forEach((btn) => {
    btn.addEventListener("click", () => {
      const qFam = btn.getAttribute("data-quick-family");
      const qTier = btn.getAttribute("data-quick-tier");
      if (compactScreen.matches) setMenu(false);
      if (qFam === "all") {
        state.family = "all";
        state.tier = "all";
      } else if (qFam) {
        state.family = state.family === qFam ? "all" : qFam;
      } else if (qTier) {
        state.tier = state.tier === qTier ? "all" : qTier;
      }
      applyFilters();
    });
  });

  els.topicChips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const topic = chip.getAttribute("data-topic") || "";
      state.q = state.q.trim().toLowerCase() === topic.toLowerCase() ? "" : topic;
      els.search.value = state.q;
      applyFilters();
    });
  });

  if (els.toggleFiltersBtn) {
    els.toggleFiltersBtn.addEventListener("click", () => {
      state.filtersCollapsed = !state.filtersCollapsed;
      safeLsSet("cns_filters_collapsed", state.filtersCollapsed ? "1" : "0");
      applyFiltersCollapseState();
    });
  }

  els.search.addEventListener("input", () => {
    state.q = els.search.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => applyFilters(), 110);
  });
  els.clearSearch.addEventListener("click", () => {
    clearTimeout(searchTimer);
    state.q = "";
    els.search.value = "";
    applyFilters();
  });
  els.sort.addEventListener("change", () => {
    state.sort = els.sort.value;
    if (state.sort === "shuffle") state.shuffleSeed = (state.shuffleSeed + 1) | 0;
    applyFilters();
  });
  els.journalFilter.addEventListener("change", () => {
    state.journal = els.journalFilter.value;
    applyFilters();
  });

  if (els.viewSwitch) {
    els.viewSwitch.querySelectorAll(".view-tab").forEach((btn) => {
      btn.addEventListener("click", () => setLayoutMode(btn.getAttribute("data-layout")));
    });
  }
  els.densityToggle.addEventListener("click", () => {
    const idx = LAYOUT_MODES.indexOf(state.layout);
    setLayoutMode(LAYOUT_MODES[(idx + 1) % LAYOUT_MODES.length]);
  });

  els.langToggle.addEventListener("click", () => {
    state.lang = state.lang === "zh" ? "en" : "zh";
    safeLsSet("cns_lang", state.lang);
    applyTranslations();
    buildJournalDropdown();
    applyFilters(true);
  });
  els.themeToggle.addEventListener("click", () => {
    state.theme = state.theme === "dark" ? "light" : "dark";
    safeLsSet("cns_theme", state.theme);
    applyTheme();
  });

  els.resetTop.addEventListener("click", resetAll);
  els.resetAll.addEventListener("click", resetAll);

  // Lightbox wiring
  els.lbClose.addEventListener("click", closeLightbox);
  els.lbBackdrop.addEventListener("click", closeLightbox);
  els.lbPrev.addEventListener("click", () => {
    if (state.lbIndex > 0) openLightbox(state.lbIndex - 1);
  });
  els.lbNext.addEventListener("click", () => {
    if (state.lbIndex >= 0 && state.lbIndex + 1 < state.filtered.length) openLightbox(state.lbIndex + 1);
  });
  const toggleZoom = () => setImageZoom(!els.lbImgWrap.classList.contains("zoomed"));
  els.lbZoom.addEventListener("click", toggleZoom);
  els.lbImg.addEventListener("click", toggleZoom);

  if (els.lbSaveBtn) {
    els.lbSaveBtn.addEventListener("click", () => {
      if (state.lbActiveFig) toggleSavedFigure(state.lbActiveFig.id);
    });
  }
  if (els.lbCopyPrompt) {
    els.lbCopyPrompt.addEventListener("click", () => {
      if (state.lbActiveFig) copyText(buildFigureReplicationPrompt(state.lbActiveFig), t("lb.copyPrompt"));
    });
  }

  els.lbCopyPy.addEventListener("click", () => {
    if (state.lbActiveFig) copyText(buildPythonSnippet(state.lbActiveFig), "Python snippet");
  });
  els.lbCopyR.addEventListener("click", () => {
    if (state.lbActiveFig) copyText(buildRSnippet(state.lbActiveFig), "R ggplot2 snippet");
  });
  els.lbCopyCss.addEventListener("click", () => {
    if (state.lbActiveFig) {
      const pal = getEffectivePaletteHexes(state.lbActiveFig);
      const css = pal.map((c, i) => `--cns-color-${i + 1}: ${c};`).join("\n");
      copyText(css, "CSS variables");
    }
  });
  els.lbCopyBib.addEventListener("click", () => {
    const fig = state.lbActiveFig;
    if (!fig) return;
    const firstAuthor = fig.authorsStr ? fig.authorsStr.split(",")[0].trim().split(" ").slice(-1)[0].replace(/[^a-zA-Z0-9]/g, "") : "Author";
    const keySuffix = (fig.pmcid || fig.doi || "item").replace(/[^a-zA-Z0-9]/g, "").slice(-10);
    const authorsBib = fig.authorsStr ? fig.authorsStr.split(",").map((s) => s.trim()).join(" and ") : "";
    const bib = `@article{${firstAuthor}${fig.year}_${keySuffix},\n  title={${fig.title}},\n  author={${authorsBib}},\n  journal={${fig.journal}},\n  year={${fig.year}},\n  doi={${fig.doi}}\n}`;
    copyText(bib, "BibTeX");
  });

  // Modals wiring
  els.paletteStudioBtn.addEventListener("click", openPaletteStudio);
  els.pmClose.addEventListener("click", () => (els.pm.hidden = true));
  els.pmBackdrop.addEventListener("click", () => (els.pm.hidden = true));
  if (els.pmCopyPrompt) els.pmCopyPrompt.addEventListener("click", () => copyText(buildAgentImportPrompt(), t("pm.copyPrompt")));
  if (els.pmCopyCuratedUrl) els.pmCopyCuratedUrl.addEventListener("click", () => copyText(`${PUBLIC_API_BASE}/curated.json`, "curated.json URL"));
  if (els.pmCopyIndexUrl) els.pmCopyIndexUrl.addEventListener("click", () => copyText(`${PUBLIC_API_BASE}/index.json`, "index.json URL"));

  if (els.savedBoardBtn && els.bm) {
    els.savedBoardBtn.addEventListener("click", openSavedBoard);
    if (els.bmClose) els.bmClose.addEventListener("click", () => (els.bm.hidden = true));
    if (els.bmBackdrop) els.bmBackdrop.addEventListener("click", () => (els.bm.hidden = true));
    if (els.bmCopyLink) {
      els.bmCopyLink.addEventListener("click", () => {
        if (!savedOrder.length) return;
        const url = `${window.location.origin}${window.location.pathname}?saved=${encodeURIComponent(savedOrder.join(","))}`;
        copyText(url, "Saved Board URL");
      });
    }
    if (els.bmCopyPack) {
      els.bmCopyPack.addEventListener("click", () => {
        const figs = resolveSavedFigures();
        if (!figs.length) return;
        const lines = [
          state.lang === "en"
            ? `Here are ${figs.length} CNS reference figures I curated. Please harmonize their palettes & layouts:`
            : `以下是我在 CNS Paper Figure Gallery 收藏的 ${figs.length} 张顶刊参考大图，请综合它们的配色与排版思路为我设计科研配图：`,
          ...figs.map((f, i) => `${i + 1}. ${f.journal} (${f.year}, ${f.figure_label}) | ${patLabel(f.sec, f.pattern)} | palette=${JSON.stringify(getEffectivePaletteHexes(f))} | ${f.highres || f.image}`),
        ];
        copyText(lines.join("\n"), t("bm.copyPack"));
      });
    }
    if (els.bmClear) {
      els.bmClear.addEventListener("click", () => {
        savedSet.clear();
        savedOrder = [];
        persistSaved();
        renderSavedBoard();
        applyFilters(true);
      });
    }
  }

  if (els.supportBtn && els.sm) {
    els.supportBtn.addEventListener("click", () => (els.sm.hidden = false));
    if (els.smClose) els.smClose.addEventListener("click", () => (els.sm.hidden = true));
    if (els.smBackdrop) els.smBackdrop.addEventListener("click", () => (els.sm.hidden = true));
  }

  document.addEventListener("keydown", (e) => {
    if (!els.lb.hidden) {
      if (e.key === "Escape") closeLightbox();
      else if (e.key === "ArrowLeft" && state.lbIndex > 0) openLightbox(state.lbIndex - 1);
      else if (e.key === "ArrowRight" && state.lbIndex >= 0 && state.lbIndex + 1 < state.filtered.length) openLightbox(state.lbIndex + 1);
    } else if (!els.pm.hidden && e.key === "Escape") {
      els.pm.hidden = true;
    } else if (els.bm && !els.bm.hidden && e.key === "Escape") {
      els.bm.hidden = true;
    } else if (els.sm && !els.sm.hidden && e.key === "Escape") {
      els.sm.hidden = true;
    } else if (
      e.key === "/" &&
      document.activeElement !== els.search &&
      !["INPUT", "TEXTAREA", "SELECT"].includes((document.activeElement && document.activeElement.tagName) || "")
    ) {
      e.preventDefault();
      els.search.focus();
    }
  });

  const io = new IntersectionObserver(
    (entries) => {
      if (entries.some((en) => en.isIntersecting)) renderNextBatch();
    },
    { rootMargin: "480px" }
  );
  io.observe(els.sentinel);
  els.sentinel.addEventListener("click", renderNextBatch);
  window.addEventListener("scroll", scheduleScrollCheck, { passive: true });
  window.addEventListener(
    "resize",
    () => {
      if (state.layout === "masonry" && getMasonryColumnCount() !== currentColCount) {
        const prevCount = state.renderedCount || PAGE_SIZE;
        state.renderedCount = 0;
        resetGalleryContainer();
        const target = Math.min(prevCount, state.filtered.length);
        while (state.renderedCount < target) {
          renderNextBatch();
        }
      }
      scheduleScrollCheck();
    },
    { passive: true }
  );

  // Instant Boot (<50ms) from BOOT (~80KB), then progressively hydrate full index in background
  applyTheme();
  readQueryParams();
  updateSavedBadge();
  applyTranslations();
  updateSectionHeaderStats();
  buildJournalDropdown();
  applyFilters();
  openDeepLinkedFigure();
  window.addEventListener("hashchange", openDeepLinkedFigure);

  requestAnimationFrame(() => {
    loadBundle(state.section);
    if (state._openSavedOnBoot) {
      openSavedBoard();
    }
  });
})();
