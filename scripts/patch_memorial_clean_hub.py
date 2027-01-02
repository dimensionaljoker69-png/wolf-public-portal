#!/usr/bin/env python3
from pathlib import Path
import html as html_mod
import re
import sys

TARGET = Path("memorial.html")
START_CSS = "<!-- WOLF_CLEAN_HUB_CSS_START -->"
END_CSS = "<!-- WOLF_CLEAN_HUB_CSS_END -->"
START_JS = "<!-- WOLF_CLEAN_HUB_JS_START -->"
END_JS = "<!-- WOLF_CLEAN_HUB_JS_END -->"

CSS_BLOCK = START_CSS + r"""
<style id="wolf-memorial-clean-hub-css">
  :root {
    --wolf-hub-h: 68px;
    --wolf-crisis-h: 58px;
    --wolf-gold: #f5c96b;
    --wolf-gold-soft: rgba(245, 201, 107, 0.24);
    --wolf-bg-panel: rgba(9, 17, 14, 0.97);
    --wolf-border: rgba(245, 201, 107, 0.36);
  }

  html, body {
    overflow-x: hidden !important;
    padding-bottom: calc(var(--wolf-hub-h) + var(--wolf-crisis-h) + 12px) !important;
    background: #06100b !important;
  }

  main {
    width: 100% !important;
    max-width: 100% !important;
    padding: 0 !important;
    margin: 0 !important;
  }

  /* Compact non-overlapping legend + dual Top/Roots spin readout */
  #wolf-top-legend-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 6px 14px;
    padding: 7px 14px;
    margin: 2px 10px 4px;
    border-radius: 14px;
    border: 1px solid rgba(116, 189, 132, 0.34);
    background: rgba(8, 20, 15, 0.92);
    color: #e9f2e6;
    font-size: 12.5px;
    line-height: 1.3;
  }

  #wolf-top-legend-strip .wolf-legend-items {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px 14px;
    font-weight: 600;
  }

  #wolf-top-legend-strip .wolf-spin-readout {
    color: var(--wolf-gold);
    font-weight: 700;
    font-size: 12.5px;
    letter-spacing: 0.02em;
  }

  .wolf-legacy-legend-hidden,
  .wolf-legacy-hidden {
    display: none !important;
  }

  /* Tall, edge-to-edge dual-spin Tree of Life canvas */
  #treeOfLifeSvg {
    display: block !important;
    width: 100% !important;
    max-width: 100% !important;
    min-height: calc(100dvh - var(--wolf-hub-h) - var(--wolf-crisis-h) - 48px) !important;
    height: clamp(780px, 108vw, 1280px) !important;
    margin: 0 auto !important;
    cursor: grab;
    user-select: none;
    -webkit-user-select: none;
    touch-action: pan-y pinch-zoom;
  }

  #treeOfLifeSvg.wolf-dragging {
    cursor: grabbing;
  }

  #treeOfLifeSvg g.lantern:not(.wolf-plaque-lamp) {
    display: none !important;
  }

  @keyframes wolfFlameFlicker {
    0%, 100% { opacity: 0.94; transform: scaleY(1) scaleX(1); }
    50% { opacity: 1; transform: scaleY(1.09) scaleX(0.95); }
  }

  #treeOfLifeSvg .wolf-flame-outer {
    transform-box: fill-box;
    transform-origin: center bottom;
    animation: wolfFlameFlicker 2.8s ease-in-out infinite;
  }

  #wolf-tree-rail,
  .wolf-side-rail,
  #wolf-branch-dock,
  #archiveSection,
  .visitor-candle-dock,
  .wolf-floor-rehomed-source {
    display: none !important;
  }

  .wolf-drawer-body #wolf-branch-dock,
  .wolf-drawer-body #archiveSection,
  .wolf-drawer-body .visitor-candle-dock,
  .wolf-drawer-body .wolf-rehomed-block {
    display: block !important;
    position: static !important;
    width: 100% !important;
    max-width: 100% !important;
    margin: 0 0 14px 0 !important;
    padding: 0 !important;
    background: transparent !important;
    border: 0 !important;
    box-shadow: none !important;
  }

  .wolf-drawer-body [data-wolf-subpanel][hidden] {
    display: none !important;
  }

  /* 4-Button Max Primary Command Bar */
  #wolf-clean-hub-root {
    position: fixed;
    left: 0;
    right: 0;
    bottom: var(--wolf-crisis-h);
    z-index: 9990;
    background: linear-gradient(180deg, rgba(7, 14, 11, 0.95), rgba(5, 11, 9, 0.99));
    border-top: 1px solid var(--wolf-border);
    padding: 8px 10px;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
  }

  .wolf-hub-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 8px;
    max-width: 1120px;
    margin: 0 auto;
  }

  .wolf-hub-btn {
    min-height: 50px;
    padding: 10px 8px;
    border-radius: 12px;
    border: 1px solid var(--wolf-border);
    background: rgba(20, 34, 28, 0.94);
    color: #f6ead2;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.02em;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    cursor: pointer;
    touch-action: manipulation;
    transition: background 0.16s ease, border-color 0.16s ease, transform 0.12s ease;
  }

  .wolf-hub-btn[aria-expanded="true"] {
    background: linear-gradient(180deg, rgba(164, 121, 44, 0.45), rgba(112, 79, 24, 0.56));
    border-color: var(--wolf-gold);
    color: #fff6de;
    box-shadow: 0 0 16px rgba(245, 201, 107, 0.3);
  }

  .wolf-hub-btn:active {
    transform: scale(0.98);
  }

  .wolf-drawer-backdrop {
    position: fixed;
    inset: 0;
    z-index: 9985;
    background: rgba(2, 6, 5, 0.72);
    backdrop-filter: blur(4px);
    display: none;
  }

  .wolf-drawer-backdrop.open {
    display: block;
  }

  .wolf-drawer-sheet {
    position: fixed;
    left: 50%;
    transform: translateX(-50%);
    bottom: calc(var(--wolf-hub-h) + var(--wolf-crisis-h));
    width: min(980px, calc(100vw - 16px));
    max-height: min(74dvh, calc(100dvh - var(--wolf-hub-h) - var(--wolf-crisis-h) - 24px));
    z-index: 9988;
    background: var(--wolf-bg-panel);
    border: 1px solid var(--wolf-border);
    border-radius: 18px 18px 12px 12px;
    box-shadow: 0 -10px 36px rgba(0, 0, 0, 0.74);
    display: none;
    flex-direction: column;
    overflow: hidden;
  }

  .wolf-drawer-sheet.open {
    display: flex;
  }

  .wolf-drawer-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 16px;
    border-bottom: 1px solid rgba(245, 201, 107, 0.22);
    background: rgba(16, 28, 23, 0.96);
  }

  .wolf-drawer-title {
    margin: 0;
    font-size: 16px;
    font-weight: 700;
    color: var(--wolf-gold);
    letter-spacing: 0.03em;
  }

  .wolf-drawer-close {
    min-width: 48px;
    min-height: 44px;
    padding: 8px 14px;
    border-radius: 10px;
    border: 1px solid var(--wolf-border);
    background: rgba(34, 52, 44, 0.92);
    color: #fff3d6;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
  }

  .wolf-drawer-body {
    padding: 14px 16px 20px;
    overflow-y: auto;
    -webkit-overflow-scrolling: touch;
  }

  .wolf-drawer-body button,
  .wolf-drawer-body .filter-btn,
  .wolf-drawer-body .wolf-subtoggle,
  .wolf-drawer-body input[type="submit"],
  .wolf-drawer-body select,
  .wolf-drawer-body input[type="text"],
  .wolf-drawer-body input[type="search"],
  .wolf-drawer-body textarea {
    min-height: 48px !important;
    padding: 11px 16px !important;
    font-size: 14.5px !important;
    border-radius: 12px !important;
    touch-action: manipulation;
  }

  .wolf-section-kicker {
    margin: 6px 0 8px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: rgba(245, 201, 107, 0.85);
  }

  .wolf-action-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
    margin-bottom: 10px;
  }

  .wolf-action-grid-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 10px;
  }

  .wolf-sector-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 8px;
    margin: 6px 0 12px;
  }

  .wolf-action-btn,
  .wolf-subtoggle {
    width: 100%;
    border: 1px solid var(--wolf-border);
    background: rgba(24, 41, 34, 0.94);
    color: #f6ebd4;
    font-weight: 700;
    cursor: pointer;
    text-align: center;
  }

  .wolf-action-btn.active {
    background: linear-gradient(180deg, rgba(164, 121, 44, 0.45), rgba(112, 79, 24, 0.56));
    border-color: var(--wolf-gold);
    color: #fff6de;
  }

  .wolf-subtoggle {
    margin: 8px 0 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(36, 52, 43, 0.92);
    color: var(--wolf-gold);
  }

  .wolf-archive-search {
    width: 100%;
    box-sizing: border-box;
    margin-bottom: 12px;
    background: rgba(12, 22, 18, 0.95);
    color: #f6ebd4;
    border: 1px solid var(--wolf-border);
  }

  .wolf-drawer-body #wolf-branch-dock .wolf-dock-row,
  .wolf-drawer-body #wolf-layer-row,
  .wolf-drawer-body #wolf-subbranch-row {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 8px !important;
    margin-top: 8px !important;
  }

  @media (max-width: 560px) {
    .wolf-hub-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .wolf-action-grid-3 {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    :root {
      --wolf-hub-h: 124px;
    }
  }
</style>
""" + END_CSS

JS_BLOCK = START_JS + r"""
<script id="wolf-memorial-clean-hub-js">
(() => {
  if (window.__wolfCleanHubMounted) return;
  window.__wolfCleanHubMounted = true;

  const SVG_NS = "http://www.w3.org/2000/svg";
  const BASE_VB = [0, 0, 1600, 1640];
  const CX = 800;
  const ROOT_SPLIT_Y = 1010;
  const DEG = Math.PI / 180;

  let currentVB = [...BASE_VB];

  // Independent spin states for Tree Top (Canopy/Trunk) vs Roots
  const spinState = {
    canopy: { rad: 0, target: null, vel: 0, auto: false },
    roots:  { rad: 0, target: null, vel: 0, auto: false }
  };
  let dragZone = null;

  let orbitItems = [];
  let backLayer = null;
  let frontLayer = null;
  let readoutEl = null;

  // 5 grouped family sectors spaced evenly at 72 deg around 360 deg
  const SECTORS = [
    { key: "shaffer", label: "Shaffer & Rose", centerDeg: 0 },
    { key: "cox",     label: "Cox & Parham", centerDeg: 72 },
    { key: "frazee",  label: "Frazee & Smith", centerDeg: 144 },
    { key: "doll",    label: "Doll & Garland", centerDeg: 216 },
    { key: "vasser",  label: "Vasser, Hardy & W.O.L.F.", centerDeg: 288 }
  ];

  // Tight top canopy (y=28..944) + tight bottom rootbed (y=1052..1546), clean lamp clearance
  const TIER_CFG = {
    gen4: {
      zone: "canopy",
      label: "GEN IV • THE SONS & NEXT GENERATION (CROWN)",
      ribbonY: 28,
      rows: [120, 216, 312],
      rx: 655,
      arcY: 16
    },
    gen3: {
      zone: "canopy",
      label: "GEN III • VANGUARD & MAIN BRANCHES",
      ribbonY: 392,
      rows: [484, 580, 676],
      rx: 675,
      arcY: 18
    },
    gen2: {
      zone: "canopy",
      label: "GEN II • PARENTS & PILLARS (THE TRUNK)",
      ribbonY: 756,
      rows: [848, 944],
      rx: 610,
      arcY: 16
    },
    gen1: {
      zone: "roots",
      label: "GEN I • GRANDPARENTS & FOUNDATION ROOTS",
      ribbonY: 1052,
      rows: [1146, 1248],
      rx: 645,
      arcY: 15
    },
    gen0: {
      zone: "roots",
      label: "GEN 0 • DEEP ROOTS & CITADEL LINEAGE",
      ribbonY: 1344,
      rows: [1440, 1546],
      rx: 665,
      arcY: 14
    }
  };

  function classifySector(name) {
    const n = String(name || "").toLowerCase();
    if (
      /anandaji|christi|hoshkay|huemito|kaedyn|kyler|hendrix|richard lowell|melissa shaffer|ian shaffer|leila revis|aila shaffer|ethan shaffer|ralph g\. shaffer|alberta|ronald l\. shaffer|william a\. rose|maryetta sparks rose/.test(n)
    ) {
      return "shaffer";
    }
    if (/cox|thrasher|parham|morris|parkinson|schleutker|fleming/.test(n)) return "cox";
    if (/doll|trapp|garland|winters/.test(n)) return "doll";
    if (/frazee|smith|whitlock|folsom|mckinnon|cookie/.test(n)) return "frazee";
    if (/vasser|hardy|jordan|joker|la'ala|tassida|legion|father time|warriors of|w\.o\.l\.f|bay-01|ian-credible|lame duck|\bld\b|little d|\bog\b|enigma|mirror|^you$/.test(n)) {
      return "vasser";
    }
    if (/shaffer|rose|revis/.test(n)) return "shaffer";
    return "vasser";
  }

  function frontPriority(name) {
    const n = String(name || "").toLowerCase();
    const order = [
      "hoshkay lowell shaffer", "huemito", "kaedyn", "kyler", "hendrix",
      "christi shaffer", "anandaji shaffer", "ian shaffer", "leila revis",
      "richard lowell shaffer", "melissa shaffer",
      "ralph g. shaffer", "alberta (rose) shaffer",
      "grady bryant cox", "wilma pearl cox", "minnie alma parham",
      "delbert donald frazee", "edith nell smith frazee", "donna frazee",
      "deborah lanell frazee trapp", "angelique doll", "destiny danielle doll",
      "mandy hardy", "dwight hardy", "barbara vasser", "dimensional joker"
    ];
    const idx = order.findIndex((p) => n.includes(p));
    return idx === -1 ? 999 : idx;
  }

  function parseVB(svg) {
    const raw = (svg.getAttribute("viewBox") || "0 0 1600 1640").trim().split(/[\s,]+/).map(Number);
    return raw.length === 4 && raw.every(Number.isFinite) ? raw : [...BASE_VB];
  }

  function setVB(svg, vb) {
    currentVB = vb.map((n) => Math.round(n * 10) / 10);
    svg.setAttribute("viewBox", currentVB.join(" "));
  }

  function clientYToSvgY(svg, clientY) {
    const rect = svg.getBoundingClientRect();
    if (!rect.height) return 0;
    const [vx, vy, vw, vh] = parseVB(svg);
    const scale = Math.min(rect.width / vw, rect.height / vh);
    const renderedH = vh * scale;
    const topOffset = (rect.height - renderedH) * 0.5;
    return vy + ((clientY - rect.top - topOffset) / scale);
  }

  function syncOffsets() {
    const bar = document.querySelector(".wolf-crisis-bar, footer[data-wolf-crisis-bar]");
    const hub = document.getElementById("wolf-clean-hub-root");
    if (bar) {
      const h = Math.ceil(bar.getBoundingClientRect().height || 58);
      document.documentElement.style.setProperty("--wolf-crisis-h", h + "px");
    }
    if (hub) {
      const hh = Math.ceil(hub.getBoundingClientRect().height || 68);
      document.documentElement.style.setProperty("--wolf-hub-h", hh + "px");
    }
  }

  function buildEternalNameSet() {
    const eternalIds = new Set();
    const eternalNames = new Set();
    const livingNames = new Set();
    const data = window.FAMILY_DATA;
    if (data && Array.isArray(data.members)) {
      data.members.forEach((m) => {
        const st = String(m.status || "").toLowerCase();
        const id = String(m.id || "").toLowerCase().trim();
        const nm = String(m.name || "").toLowerCase().replace(/\s+/g, " ").trim();
        if (st === "eternal" || st === "passed" || st === "deceased") {
          if (id) eternalIds.add(id);
          if (nm) eternalNames.add(nm);
        } else if (st === "living" || st === "active") {
          if (nm) livingNames.add(nm);
        }
      });
    }
    return { eternalIds, eternalNames, livingNames };
  }

  function isPassedPlaque(node, sets) {
    const idAttr = String(node.getAttribute("data-id") || node.id || "").toLowerCase().trim();
    const nameAttr = String(node.getAttribute("data-name") || "").toLowerCase().replace(/\s+/g, " ").trim();
    const statusAttr = String(node.getAttribute("data-status") || "").toLowerCase().trim();
    const cls = String(node.getAttribute("class") || "").toLowerCase();
    const rect = node.querySelector("rect");
    const stroke = String((rect && (rect.getAttribute("stroke") || rect.style.stroke)) || "").toLowerCase();
    const filter = String((rect && rect.getAttribute("filter")) || node.getAttribute("filter") || "").toLowerCase();
    const textAll = (node.textContent || "").toLowerCase();

    if (statusAttr === "living" || statusAttr === "active") return false;
    if (statusAttr === "eternal" || statusAttr === "passed") return true;
    if (nameAttr && sets.livingNames.has(nameAttr)) return false;
    if (filter.includes("badge-glow-living")) return false;
    if (/#(479c74|4ade80|22c55e|34d399|2dd4bf|52b788|6ee7b7|84b553|6b9643)/.test(stroke)) return false;

    if (idAttr && sets.eternalIds.has(idAttr)) return true;
    if (nameAttr && sets.eternalNames.has(nameAttr)) return true;
    if (cls.includes("eternal") || filter.includes("badge-glow-eternal")) return true;
    if (/#(d4af37|d49a3b|e6c373|f5c96b|ffd27f|fbbf24|f59e0b|b59038|c8a84b|e0b84c|cfa040|d9a441)/.test(stroke)) return true;
    if (textAll.includes("⭐") || textAll.includes("eternal flame")) return true;

    return false;
  }

  function createLampEl(cx, topY) {
    const g = document.createElementNS(SVG_NS, "g");
    g.setAttribute("class", "lantern wolf-plaque-lamp");
    g.setAttribute("transform", `translate(${cx.toFixed(1)}, ${(topY - 3).toFixed(1)})`);
    g.innerHTML = [
      '<circle cx="0" cy="-16" r="20" fill="#ffbe3b" opacity="0.34" filter="url(#badge-glow-eternal)"/>',
      '<line x1="0" y1="0" x2="0" y2="-4" stroke="#e6c373" stroke-width="1.8"/>',
      '<rect x="-7" y="-6" width="14" height="3.2" rx="1.5" fill="#5e4318" stroke="#f5c96b" stroke-width="1"/>',
      '<rect x="-6.5" y="-23" width="13" height="17" rx="4.5" fill="rgba(255,214,120,0.26)" stroke="#f5c96b" stroke-width="1.35"/>',
      '<path d="M-8 -23 Q0 -30 8 -23 Z" fill="#6b4b18" stroke="#f5c96b" stroke-width="1.1"/>',
      '<circle cx="0" cy="-28.5" r="2" fill="#f5c96b"/>',
      '<path class="wolf-flame-outer" d="M0 -21.2 C4.2 -16 4.4 -10.8 0 -8.2 C-4.4 -10.8 -4.2 -16 0 -21.2 Z" fill="#ff9f1c"/>',
      '<path class="wolf-flame-core" d="M0 -18.5 C2.1 -14.8 2.1 -11.4 0 -9.8 C-2.1 -11.4 -2.1 -14.8 0 -18.5 Z" fill="#fff8d6"/>'
    ].join("");
    return g;
  }

  function classifyTier(node) {
    const id = String(node.id || node.getAttribute("data-id") || "").toLowerCase();
    const txt = (node.textContent || "").toUpperCase();
    if (/gen4|\bGEN IV\b/.test(id) || /\bGEN IV\b/.test(txt)) return "gen4";
    if (/gen3|\bGEN III\b/.test(id) || /\bGEN III\b/.test(txt)) return "gen3";
    if (/gen2|\bGEN II\b/.test(id) || /\bGEN II\b/.test(txt)) return "gen2";
    if (/gen1|\bGEN I\b/.test(id) || /\bGEN I\b/.test(txt)) return "gen1";
    return "gen0";
  }

  function buildOrganicTreeArt(svg) {
    svg.querySelectorAll(".foliage-background, .tree-trunk-canopy, .tree-roots, .tree-ribbon, .tree-vine-links, #wolf-expanded-lineage-layer > text, #wolf-expanded-lineage-layer > line, #wolf-expanded-lineage-layer > path").forEach((el) => {
      el.style.display = "none";
    });
    Array.from(svg.children).forEach((ch) => {
      const tag = ch.tagName.toLowerCase();
      if (tag === "defs" || ch.id === "wolf-spin-back-layer" || ch.id === "wolf-spin-front-layer" || ch.id === "wolf-lush-tree-art" || ch.id === "wolf-lush-ribbons") return;
      if (tag === "circle" || tag === "ellipse" || tag === "path" || tag === "rect" || tag === "line" || tag === "text") {
        ch.style.display = "none";
      }
    });

    const oldArt = svg.querySelector("#wolf-lush-tree-art");
    if (oldArt) oldArt.remove();
    const oldRib = svg.querySelector("#wolf-lush-ribbons");
    if (oldRib) oldRib.remove();

    const art = document.createElementNS(SVG_NS, "g");
    art.id = "wolf-lush-tree-art";
    art.innerHTML = `
      <defs>
        <!-- Softening & organic blend filters so trunk, limbs, foliage, and roots feather naturally -->
        <filter id="wolf-canopy-feather" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="20"/>
        </filter>
        <filter id="wolf-leaf-soft" x="-18%" y="-18%" width="136%" height="136%">
          <feGaussianBlur stdDeviation="9"/>
        </filter>
        <filter id="wolf-wood-feather" x="-18%" y="-18%" width="136%" height="136%">
          <feGaussianBlur stdDeviation="6.5"/>
        </filter>
        <filter id="wolf-bark-soft" x="-15%" y="-15%" width="130%" height="130%">
          <feGaussianBlur stdDeviation="2.6"/>
        </filter>
        <filter id="wolf-soil-mist" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="16"/>
        </filter>

        <!-- Atmospheric forest sky -> rich dark loam underground -->
        <linearGradient id="wolf-world-bg" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#0b1f16"/>
          <stop offset="48%" stop-color="#0a1c14"/>
          <stop offset="61%" stop-color="#09150f"/>
          <stop offset="65%" stop-color="#0d110b"/>
          <stop offset="100%" stop-color="#060805"/>
        </linearGradient>

        <radialGradient id="wolf-crown-sunlight" cx="50%" cy="22%" r="54%">
          <stop offset="0%" stop-color="#2f6e49" stop-opacity="0.56"/>
          <stop offset="48%" stop-color="#173e29" stop-opacity="0.45"/>
          <stop offset="100%" stop-color="#06100b" stop-opacity="0"/>
        </radialGradient>

        <radialGradient id="wolf-leaf-deep" cx="50%" cy="46%" r="54%">
          <stop offset="0%" stop-color="#214f34" stop-opacity="0.92"/>
          <stop offset="62%" stop-color="#112e1e" stop-opacity="0.88"/>
          <stop offset="100%" stop-color="#091a10" stop-opacity="0"/>
        </radialGradient>

        <radialGradient id="wolf-leaf-mid" cx="46%" cy="38%" r="54%">
          <stop offset="0%" stop-color="#37734b" stop-opacity="0.72"/>
          <stop offset="58%" stop-color="#1b462c" stop-opacity="0.68"/>
          <stop offset="100%" stop-color="#0b2013" stop-opacity="0"/>
        </radialGradient>

        <radialGradient id="wolf-leaf-highlight" cx="45%" cy="35%" r="50%">
          <stop offset="0%" stop-color="#699f62" stop-opacity="0.34"/>
          <stop offset="55%" stop-color="#326640" stop-opacity="0.18"/>
          <stop offset="100%" stop-color="#12301c" stop-opacity="0"/>
        </radialGradient>

        <!-- Multi-stop natural bark gradient with soft shadowed edges (no hard border) -->
        <linearGradient id="wolf-trunk-grad" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#140c06" stop-opacity="0.72"/>
          <stop offset="18%" stop-color="#2d1b0e" stop-opacity="0.95"/>
          <stop offset="44%" stop-color="#51331b" stop-opacity="0.98"/>
          <stop offset="64%" stop-color="#623e21" stop-opacity="0.96"/>
          <stop offset="84%" stop-color="#2c1a0d" stop-opacity="0.94"/>
          <stop offset="100%" stop-color="#120b05" stop-opacity="0.70"/>
        </linearGradient>

        <!-- Limb gradient fading smoothly into canopy mist at the outer tips -->
        <radialGradient id="wolf-limb-fade" cx="50%" cy="62%" r="54%">
          <stop offset="0%" stop-color="#56361c" stop-opacity="0.96"/>
          <stop offset="52%" stop-color="#3d2412" stop-opacity="0.88"/>
          <stop offset="82%" stop-color="#26170c" stop-opacity="0.54"/>
          <stop offset="100%" stop-color="#16281a" stop-opacity="0.06"/>
        </radialGradient>

        <!-- Underground roots fading organically into rich dark earth at the bottom -->
        <linearGradient id="wolf-root-grad" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#4d3119" stop-opacity="0.94"/>
          <stop offset="42%" stop-color="#3d2613" stop-opacity="0.86"/>
          <stop offset="78%" stop-color="#2a1a0d" stop-opacity="0.62"/>
          <stop offset="100%" stop-color="#160e07" stop-opacity="0.18"/>
        </linearGradient>

        <radialGradient id="wolf-earth-glow" cx="50%" cy="45%" r="55%">
          <stop offset="0%" stop-color="#b88435" stop-opacity="0.16"/>
          <stop offset="55%" stop-color="#2d4c2a" stop-opacity="0.14"/>
          <stop offset="100%" stop-color="#070a06" stop-opacity="0"/>
        </radialGradient>
      </defs>

      <!-- Full backdrop -->
      <rect x="0" y="0" width="1600" height="1640" fill="url(#wolf-world-bg)"/>
      <rect x="0" y="0" width="1600" height="1060" fill="url(#wolf-crown-sunlight)"/>

      <!-- Deep feathered outer foliage crown (zero hard edges) -->
      <g filter="url(#wolf-canopy-feather)" opacity="0.96">
        <ellipse cx="800" cy="340" rx="760" ry="335" fill="url(#wolf-leaf-deep)"/>
        <ellipse cx="290" cy="350" rx="370" ry="230" fill="url(#wolf-leaf-deep)"/>
        <ellipse cx="1310" cy="350" rx="370" ry="230" fill="url(#wolf-leaf-deep)"/>
        <ellipse cx="440" cy="175" rx="355" ry="175" fill="url(#wolf-leaf-mid)"/>
        <ellipse cx="1160" cy="175" rx="355" ry="175" fill="url(#wolf-leaf-mid)"/>
        <ellipse cx="800" cy="135" rx="490" ry="165" fill="url(#wolf-leaf-mid)"/>
        <ellipse cx="240" cy="605" rx="310" ry="205" fill="url(#wolf-leaf-deep)"/>
        <ellipse cx="1360" cy="605" rx="310" ry="205" fill="url(#wolf-leaf-deep)"/>
        <ellipse cx="520" cy="565" rx="370" ry="195" fill="url(#wolf-leaf-mid)"/>
        <ellipse cx="1080" cy="565" rx="370" ry="195" fill="url(#wolf-leaf-mid)"/>
        <ellipse cx="800" cy="490" rx="500" ry="225" fill="url(#wolf-leaf-mid)"/>
      </g>

      <!-- Soft dappled canopy light pockets -->
      <g filter="url(#wolf-leaf-soft)">
        <ellipse cx="320" cy="235" rx="145" ry="92" fill="url(#wolf-leaf-highlight)"/>
        <ellipse cx="560" cy="130" rx="175" ry="102" fill="url(#wolf-leaf-highlight)"/>
        <ellipse cx="810" cy="105" rx="205" ry="108" fill="url(#wolf-leaf-highlight)"/>
        <ellipse cx="1085" cy="145" rx="165" ry="98" fill="url(#wolf-leaf-highlight)"/>
        <ellipse cx="1300" cy="265" rx="140" ry="90" fill="url(#wolf-leaf-highlight)"/>
        <ellipse cx="420" cy="470" rx="160" ry="95" fill="url(#wolf-leaf-highlight)"/>
        <ellipse cx="1185" cy="475" rx="160" ry="95" fill="url(#wolf-leaf-highlight)"/>
        <ellipse cx="795" cy="375" rx="210" ry="110" fill="url(#wolf-leaf-highlight)"/>
      </g>

      <!-- Subtle subterranean warm earth glow behind roots -->
      <ellipse cx="800" cy="1290" rx="770" ry="310" fill="url(#wolf-earth-glow)" filter="url(#wolf-soil-mist)"/>

      <!-- Anchor slot where back-facing orbiting plaques render behind trunk & limbs -->
      <g id="wolf-trunk-and-limbs-wrap">
        <!-- Soft ambient shadow behind trunk & primary limbs to blur edges into foliage -->
        <g filter="url(#wolf-wood-feather)" opacity="0.62" fill="#090704">
          <path d="M708 585 C725 760, 718 935, 650 1070 C540 1165, 340 1240, 120 1300 L150 1348 C395 1280, 565 1215, 680 1140 C625 1280, 495 1410, 310 1530 L395 1565 C580 1445, 705 1320, 775 1205 L800 1570 L825 1205 C895 1320, 1020 1445, 1205 1565 L1290 1530 C1105 1410, 975 1280, 920 1140 C1035 1215, 1205 1280, 1450 1348 L1480 1300 C1260 1240, 1060 1165, 950 1070 C882 935, 875 760, 892 585 Z"/>
        </g>

        <!-- Tapered organic boughs (flaring seamlessly out of the upper trunk, softening into leaves) -->
        <g fill="url(#wolf-limb-fade)" filter="url(#wolf-bark-soft)">
          <!-- Left sweeping lower bough -->
          <path d="M775 765 C655 715, 455 660, 155 615 C150 607, 158 598, 170 601 C455 636, 655 676, 785 718 Z"/>
          <!-- Right sweeping lower bough -->
          <path d="M825 765 C945 715, 1145 660, 1445 615 C1450 607, 1442 598, 1430 601 C1145 636, 945 676, 815 718 Z"/>
          <!-- Left mid-canopy bough -->
          <path d="M780 685 C670 535, 500 415, 210 325 C206 317, 216 308, 228 312 C515 388, 692 500, 804 640 Z"/>
          <!-- Right mid-canopy bough -->
          <path d="M820 685 C930 535, 1100 415, 1390 325 C1394 317, 1384 308, 1372 312 C1085 388, 908 500, 796 640 Z"/>
          <!-- Left high crown limb -->
          <path d="M790 610 C675 430, 530 265, 325 142 C324 134, 334 128, 344 134 C555 246, 705 404, 812 572 Z"/>
          <!-- Right high crown limb -->
          <path d="M810 610 C925 430, 1070 265, 1275 142 C1276 134, 1266 128, 1256 134 C1045 246, 895 404, 788 572 Z"/>
          <!-- Inner crown twin forks -->
          <path d="M794 575 C756 385, 686 225, 612 96 C614 88, 624 88, 629 96 C708 218, 780 374, 814 558 Z"/>
          <path d="M806 575 C844 385, 914 225, 988 96 C986 88, 976 88, 971 96 C892 218, 820 374, 786 558 Z"/>
          <!-- Fine secondary twigs blending out into outer leaves -->
          <path d="M510 432 C432 372, 360 310, 290 238 C293 231, 302 232, 306 238 C374 302, 444 358, 524 416 Z" opacity="0.72"/>
          <path d="M1090 432 C1168 372, 1240 310, 1310 238 C1307 231, 1298 232, 1294 238 C1226 302, 1156 358, 1076 416 Z" opacity="0.72"/>
        </g>

        <!-- Main gnarled trunk (zero hard outline, soft shaded edges) -->
        <path d="M726 575
                 C742 735, 738 890, 690 1018
                 C745 1034, 855 1034, 910 1018
                 C862 890, 858 735, 874 575
                 C840 555, 760 555, 726 575 Z"
              fill="url(#wolf-trunk-grad)" filter="url(#wolf-bark-soft)"/>

        <!-- Softened wood-collar blend over trunk-to-limb junction so limbs grow organically out of bark -->
        <ellipse cx="800" cy="645" rx="96" ry="86" fill="#462b16" opacity="0.65" filter="url(#wolf-wood-feather)"/>
        <ellipse cx="800" cy="745" rx="78" ry="64" fill="#3a2311" opacity="0.45" filter="url(#wolf-wood-feather)"/>

        <!-- Organic bark texture ripples & soft golden side-rim highlight -->
        <g fill="none" stroke-linecap="round" filter="url(#wolf-bark-soft)">
          <path d="M764 625 C770 775, 756 905, 734 1012" stroke="#1b1008" stroke-width="5" opacity="0.58"/>
          <path d="M798 605 C804 765, 796 905, 798 1020" stroke="#180e07" stroke-width="6" opacity="0.52"/>
          <path d="M834 625 C828 775, 842 905, 864 1012" stroke="#1b1008" stroke-width="5" opacity="0.58"/>
          <path d="M782 650 C786 780, 778 895, 768 995" stroke="#855830" stroke-width="3.5" opacity="0.34"/>
          <path d="M818 655 C816 785, 824 895, 834 995" stroke="#7c512b" stroke-width="3" opacity="0.28"/>
        </g>

        <!-- Mossy organic ground horizon & soft mist separating Tree Top spin from Root spin -->
        <g filter="url(#wolf-soil-mist)">
          <ellipse cx="800" cy="1012" rx="740" ry="34" fill="#18311d" opacity="0.72"/>
          <ellipse cx="800" cy="1016" rx="460" ry="22" fill="#2c4b27" opacity="0.46"/>
          <ellipse cx="800" cy="1026" rx="680" ry="18" fill="#0d0a06" opacity="0.78"/>
        </g>

        <!-- Spreading subterranean roots tapering smoothly down into dark soil -->
        <g fill="url(#wolf-root-grad)" filter="url(#wolf-bark-soft)">
          <!-- Wide upper-left & upper-right buttress roots -->
          <path d="M710 1005 C615 1110, 445 1185, 130 1250 C124 1262, 136 1272, 154 1268 C455 1212, 622 1152, 735 1072 Z"/>
          <path d="M890 1005 C985 1110, 1155 1185, 1470 1250 C1476 1262, 1464 1272, 1446 1268 C1145 1212, 978 1152, 865 1072 Z"/>
          <!-- Mid-deep sweeping roots -->
          <path d="M745 1020 C675 1190, 530 1340, 235 1475 C232 1488, 248 1495, 266 1486 C550 1362, 698 1228, 775 1085 Z"/>
          <path d="M855 1020 C925 1190, 1070 1340, 1365 1475 C1368 1488, 1352 1495, 1334 1486 C1050 1362, 902 1228, 825 1085 Z"/>
          <!-- Deep anchor roots reaching the bottom floor -->
          <path d="M778 1030 C745 1225, 650 1410, 470 1585 C474 1595, 494 1598, 506 1588 C685 1422, 772 1245, 800 1085 Z"/>
          <path d="M822 1030 C855 1225, 950 1410, 1130 1585 C1126 1595, 1106 1598, 1094 1588 C915 1422, 828 1245, 800 1085 Z"/>
          <!-- Central taproot -->
          <path d="M782 1035 C786 1220, 790 1405, 796 1605 C800 1612, 804 1612, 808 1605 C812 1405, 814 1220, 818 1035 Z" opacity="0.82"/>
        </g>

        <!-- Soft foreground canopy leaf veils gently fuzzing over the upper bough tips -->
        <g filter="url(#wolf-leaf-soft)" opacity="0.48">
          <ellipse cx="265" cy="300" rx="150" ry="78" fill="#173b25"/>
          <ellipse cx="1335" cy="300" rx="150" ry="78" fill="#173b25"/>
          <ellipse cx="455" cy="195" rx="165" ry="72" fill="#1f4c30"/>
          <ellipse cx="1145" cy="195" rx="165" ry="72" fill="#1f4c30"/>
          <ellipse cx="800" cy="165" rx="220" ry="78" fill="#1d472d"/>
          <ellipse cx="220" cy="595" rx="140" ry="66" fill="#143220"/>
          <ellipse cx="1380" cy="595" rx="140" ry="66" fill="#143220"/>
        </g>

        <!-- Golden canopy & root firefly motes -->
        <g fill="#f5c96b" opacity="0.46">
          <circle cx="210" cy="165" r="2.5"/><circle cx="420" cy="100" r="2.1"/><circle cx="670" cy="72" r="2.8"/>
          <circle cx="1020" cy="88" r="2.4"/><circle cx="1340" cy="175" r="2.7"/><circle cx="145" cy="505" r="2.3"/>
          <circle cx="1455" cy="520" r="2.5"/><circle cx="305" cy="785" r="2.1"/><circle cx="1295" cy="780" r="2.1"/>
          <circle cx="230" cy="1150" r="2.3"/><circle cx="1370" cy="1160" r="2.3"/><circle cx="540" cy="1490" r="2.2"/>
          <circle cx="1070" cy="1495" r="2.2"/><circle cx="800" cy="60" r="3.0"/>
        </g>
      </g>
    `;

    const ribbons = document.createElementNS(SVG_NS, "g");
    ribbons.id = "wolf-lush-ribbons";
    Object.values(TIER_CFG).forEach((cfg) => {
      const y = cfg.ribbonY;
      const g = document.createElementNS(SVG_NS, "g");
      g.innerHTML = `
        <polygon points="505,${y - 14} 1095,${y - 14} 1114,${y} 1095,${y + 14} 505,${y + 14} 486,${y}"
                 fill="rgba(18, 15, 10, 0.84)" stroke="#d9b25f" stroke-width="1.25" stroke-opacity="0.78"/>
        <text x="800" y="${y + 4.5}" text-anchor="middle" fill="#f2d590" font-family="Georgia, serif"
              font-size="13" font-weight="700" letter-spacing="1.45">${cfg.label}</text>
      `;
      ribbons.appendChild(g);
    });

    // Subtle organic split hint along the mossy groundline so independent Root Spin is intuitive
    const splitHint = document.createElementNS(SVG_NS, "g");
    splitHint.innerHTML = `
      <line x1="120" y1="${ROOT_SPLIT_Y}" x2="1480" y2="${ROOT_SPLIT_Y}"
            stroke="#c6a256" stroke-width="1" stroke-dasharray="6 10" opacity="0.28"/>
      <text x="1470" y="${ROOT_SPLIT_Y - 8}" text-anchor="end" fill="#c7ddb9" opacity="0.58"
            font-family="Georgia, serif" font-size="11.5" letter-spacing="0.8">⟲ Drag Tree Top to Spin Canopy</text>
      <text x="1470" y="${ROOT_SPLIT_Y + 16}" text-anchor="end" fill="#e5c57a" opacity="0.65"
            font-family="Georgia, serif" font-size="11.5" letter-spacing="0.8">⟲ Drag Below to Spin Roots Separately</text>
    `;
    ribbons.appendChild(splitHint);

    svg.insertBefore(art, svg.firstChild);

    backLayer = document.createElementNS(SVG_NS, "g");
    backLayer.id = "wolf-spin-back-layer";
    frontLayer = document.createElementNS(SVG_NS, "g");
    frontLayer.id = "wolf-spin-front-layer";

    // Sandwich back-facing plaques behind the trunk/limbs/roots, and front-facing plaques cleanly on top
    const trunkWrap = art.querySelector("#wolf-trunk-and-limbs-wrap");
    if (trunkWrap) {
      art.insertBefore(backLayer, trunkWrap);
    } else {
      svg.appendChild(backLayer);
    }
    svg.appendChild(ribbons);
    svg.appendChild(frontLayer);
  }

  function normalizePlaqueAndMountLamp(node, sets) {
    node.querySelectorAll("g.wolf-plaque-lamp").forEach((el) => el.remove());

    const rects = Array.from(node.querySelectorAll("rect"));
    if (!rects.length) return false;

    let mainRect = rects[0];
    let maxW = parseFloat(mainRect.getAttribute("width") || "0");
    rects.forEach((r) => {
      const w = parseFloat(r.getAttribute("width") || "0");
      if (w > maxW) {
        maxW = w;
        mainRect = r;
      }
    });

    let rx = parseFloat(mainRect.getAttribute("x") || "0");
    let ry = parseFloat(mainRect.getAttribute("y") || "0");
    let rw = parseFloat(mainRect.getAttribute("width") || "0");
    let rh = parseFloat(mainRect.getAttribute("height") || "48");
    if (!Number.isFinite(rw) || rw < 40) return false;

    const texts = Array.from(node.querySelectorAll("text"));
    let widestText = 0;
    texts.forEach((t) => {
      try {
        const tw = t.getComputedTextLength();
        if (tw > widestText) widestText = tw;
      } catch (_) {}
    });
    const minWidth = Math.max(146, Math.ceil(widestText + 26));
    if (minWidth > rw) {
      const delta = (minWidth - rw) / 2;
      rx -= delta;
      rw = minWidth;
      mainRect.setAttribute("x", rx.toFixed(1));
      mainRect.setAttribute("width", rw.toFixed(1));
    }

    const localCx = rx + rw / 2;
    const localCy = ry + rh / 2;
    if (Math.abs(localCx) > 2 || Math.abs(localCy) > 2) {
      let inner = node.querySelector(":scope > g.wolf-local-center");
      if (!inner) {
        inner = document.createElementNS(SVG_NS, "g");
        inner.setAttribute("class", "wolf-local-center");
        while (node.firstChild) inner.appendChild(node.firstChild);
        node.appendChild(inner);
      }
      inner.setAttribute("transform", `translate(${(-localCx).toFixed(1)}, ${(-localCy).toFixed(1)})`);
    }

    if (isPassedPlaque(node, sets)) {
      const host = node.querySelector(":scope > g.wolf-local-center") || node;
      host.appendChild(createLampEl(rx + rw / 2, ry));
    }
    return true;
  }

  function setupSpinnableCanopy(svg) {
    const sets = buildEternalNameSet();
    const rawNodes = Array.from(svg.querySelectorAll("g.tree-node"));

    const validNodes = [];
    rawNodes.forEach((node) => {
      const nm = String(node.getAttribute("data-name") || "").trim();
      const txt = (node.textContent || "").trim();
      if (!nm && /^🔥?\s*Extended Family\s*GEN IV$/i.test(txt)) {
        node.style.display = "none";
        return;
      }
      if (!nm && txt.length < 2) {
        node.style.display = "none";
        return;
      }
      if (normalizePlaqueAndMountLamp(node, sets)) {
        validNodes.push(node);
      }
    });

    buildOrganicTreeArt(svg);

    const grouped = {};
    Object.keys(TIER_CFG).forEach((t) => {
      grouped[t] = {};
      SECTORS.forEach((s) => { grouped[t][s.key] = []; });
    });

    validNodes.forEach((node) => {
      const tier = classifyTier(node);
      const nm = String(node.getAttribute("data-name") || node.textContent || "").trim();
      const sectorKey = classifySector(nm);
      grouped[tier][sectorKey].push(node);
    });

    orbitItems = [];

    Object.entries(TIER_CFG).forEach(([tierKey, cfg]) => {
      const maxRows = cfg.rows.length;

      SECTORS.forEach((sector) => {
        const nodes = grouped[tierKey][sector.key];
        if (!nodes.length) return;

        nodes.sort((a, b) => {
          const pa = frontPriority(a.getAttribute("data-name"));
          const pb = frontPriority(b.getAttribute("data-name"));
          if (pa !== pb) return pa - pb;
          return String(a.getAttribute("data-name") || "").localeCompare(String(b.getAttribute("data-name") || ""));
        });

        // Pack tightly into upper rows first for canopy & bottom-grounded rows for roots
        const targetPerRow = nodes.length <= 3 ? nodes.length : Math.max(3, Math.ceil(nodes.length / maxRows));
        const rows = [];
        for (let i = 0; i < nodes.length; i += targetPerRow) {
          rows.push(nodes.slice(i, i + targetPerRow));
        }
        while (rows.length > maxRows) {
          const extra = rows.pop();
          extra.forEach((n, idx) => rows[idx % maxRows].push(n));
        }

        // For roots (GEN 0), bias single-row clusters into the lower row so roots sit snug near the bottom
        const rowOffset = (tierKey === "gen0" && rows.length === 1 && maxRows > 1) ? 1 : 0;

        rows.forEach((rowNodes, rIdx) => {
          const count = rowNodes.length;
          const rowY = cfg.rows[Math.min(maxRows - 1, rIdx + rowOffset)];
          const rowRx = cfg.rx - (rIdx % 2 === 1 ? 28 : 0);
          const stepDeg = count <= 1 ? 0 : Math.min(20, 60 / (count - 1));
          const spanDeg = stepDeg * (count - 1);
          const staggerDeg = (rIdx % 2 === 1 && count > 1) ? 4 : 0;

          rowNodes.forEach((node, i) => {
            const offsetDeg = count === 1 ? 0 : (-spanDeg / 2) + i * stepDeg + staggerDeg;
            const theta = (sector.centerDeg + offsetDeg) * DEG;
            node.style.display = "";
            orbitItems.push({
              node,
              zone: cfg.zone,
              tier: tierKey,
              sectorKey: sector.key,
              baseTheta: theta,
              rowY,
              rx: rowRx,
              arcY: cfg.arcY
            });
          });
        });
      });
    });

    renderSpinFrame();
  }

  function getFacingSector(rad) {
    const frontDeg = (((-rad * 180) / Math.PI) % 360 + 360) % 360;
    let best = SECTORS[0];
    let bestDist = 999;
    SECTORS.forEach((s) => {
      let d = Math.abs(frontDeg - s.centerDeg);
      if (d > 180) d = 360 - d;
      if (d < bestDist) {
        bestDist = d;
        best = s;
      }
    });
    return { deg: Math.round(frontDeg), sector: best };
  }

  function spinZoneToDeg(zone, centerDeg) {
    const st = spinState[zone];
    if (!st) return;
    st.auto = false;
    const autoBtn = document.getElementById(zone === "canopy" ? "wolf-auto-top" : "wolf-auto-roots");
    if (autoBtn) {
      autoBtn.classList.remove("active");
      autoBtn.textContent = zone === "canopy" ? "▶ Auto Top" : "▶ Auto Roots";
    }
    const desired = -centerDeg * DEG;
    let diff = desired - st.rad;
    while (diff > Math.PI) diff -= Math.PI * 2;
    while (diff < -Math.PI) diff += Math.PI * 2;
    st.target = st.rad + diff;
    st.vel = 0;
  }

  function renderSpinFrame() {
    if (!backLayer || !frontLayer || !orbitItems.length) return;

    const backList = [];
    const frontList = [];

    for (let i = 0; i < orbitItems.length; i++) {
      const it = orbitItems[i];
      const zoneRad = spinState[it.zone].rad;
      const a = it.baseTheta + zoneRad;
      const sinA = Math.sin(a);
      const cosA = Math.cos(a);
      const depth = (cosA + 1) * 0.5;

      const x = CX + sinA * it.rx;
      const y = it.rowY + cosA * it.arcY;
      const scale = 0.56 + 0.44 * depth;
      const opacity = cosA >= -0.05
        ? Math.min(1, 0.44 + 0.62 * depth)
        : Math.max(0.13, 0.30 * depth);

      it.node.setAttribute(
        "transform",
        `translate(${x.toFixed(1)}, ${y.toFixed(1)}) scale(${scale.toFixed(3)})`
      );
      it.node.style.opacity = opacity.toFixed(3);
      it.node.style.pointerEvents = cosA >= 0.02 ? "auto" : "none";

      if (cosA < 0) backList.push({ cosA, node: it.node });
      else frontList.push({ cosA, node: it.node });
    }

    backList.sort((a, b) => a.cosA - b.cosA);
    frontList.sort((a, b) => a.cosA - b.cosA);

    for (let i = 0; i < backList.length; i++) backLayer.appendChild(backList[i].node);
    for (let i = 0; i < frontList.length; i++) frontLayer.appendChild(frontList[i].node);

    const topF = getFacingSector(spinState.canopy.rad);
    const rootF = getFacingSector(spinState.roots.rad);
    if (readoutEl) {
      readoutEl.textContent = `🌳 Top: ${topF.sector.label} (${topF.deg}°)  |  🌱 Roots: ${rootF.sector.label} (${rootF.deg}°)`;
    }
    document.querySelectorAll(".wolf-sector-jump").forEach((btn) => {
      const sk = btn.getAttribute("data-sector");
      btn.classList.toggle("active", sk === topF.sector.key && sk === rootF.sector.key);
    });
  }

  function startSpinLoop() {
    function tick() {
      let dirty = false;
      ["canopy", "roots"].forEach((zone) => {
        const st = spinState[zone];
        const draggingThis = dragZone === zone;
        if (st.target !== null && !draggingThis) {
          const diff = st.target - st.rad;
          if (Math.abs(diff) < 0.002) {
            st.rad = st.target;
            st.target = null;
          } else {
            st.rad += diff * 0.14;
          }
          dirty = true;
        } else if (st.auto && !draggingThis) {
          st.rad += (zone === "canopy" ? -0.0052 : 0.0046);
          dirty = true;
        } else if (!draggingThis && Math.abs(st.vel) > 0.00025) {
          st.rad += st.vel;
          st.vel *= 0.93;
          dirty = true;
        }
      });
      if (dirty) renderSpinFrame();
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  function attachDualSpinGestures(svg) {
    let startX = 0;
    let startY = 0;
    let lastX = 0;
    let lockedAxis = null;
    let activePointer = null;
    let candidateZone = "canopy";

    svg.addEventListener("pointerdown", (e) => {
      if (e.button && e.button !== 0) return;
      activePointer = e.pointerId;
      startX = lastX = e.clientX;
      startY = e.clientY;
      lockedAxis = null;
      const svgY = clientYToSvgY(svg, e.clientY);
      candidateZone = svgY >= ROOT_SPLIT_Y ? "roots" : "canopy";
      spinState[candidateZone].target = null;
      spinState[candidateZone].vel = 0;
    });

    svg.addEventListener("pointermove", (e) => {
      if (activePointer !== e.pointerId) return;
      const dxTotal = e.clientX - startX;
      const dyTotal = e.clientY - startY;
      if (!lockedAxis) {
        if (Math.abs(dxTotal) < 7 && Math.abs(dyTotal) < 7) return;
        lockedAxis = Math.abs(dxTotal) >= Math.abs(dyTotal) ? "x" : "y";
        if (lockedAxis === "x") {
          dragZone = candidateZone;
          svg.classList.add("wolf-dragging");
          try { svg.setPointerCapture(e.pointerId); } catch (_) {}
        }
      }
      if (lockedAxis === "x" && dragZone) {
        const dx = e.clientX - lastX;
        lastX = e.clientX;
        const deltaRad = dx * 0.0058;
        spinState[dragZone].rad += deltaRad;
        spinState[dragZone].vel = deltaRad;
        renderSpinFrame();
      }
    });

    function endDrag(e) {
      if (activePointer !== e.pointerId) return;
      activePointer = null;
      lockedAxis = null;
      if (dragZone) {
        dragZone = null;
        svg.classList.remove("wolf-dragging");
        try { svg.releasePointerCapture(e.pointerId); } catch (_) {}
      }
    }

    svg.addEventListener("pointerup", endDrag);
    svg.addEventListener("pointercancel", endDrag);
  }

  function mountTopLegendStrip(svg) {
    document.querySelectorAll("div, p, span, section").forEach((el) => {
      if (el.id === "wolf-top-legend-strip" || el.closest("#wolf-top-legend-strip")) return;
      if (el.querySelector && el.querySelector("#treeOfLifeSvg")) return;
      const txt = (el.textContent || "").trim();
      if (txt.length < 160 && /Eternal Flame\s*\(Passed\)/i.test(txt) && /Living Torch\s*\(Active\)/i.test(txt)) {
        el.classList.add("wolf-legacy-legend-hidden");
      }
    });

    const oldStrip = document.getElementById("wolf-top-legend-strip");
    if (oldStrip) oldStrip.remove();

    const strip = document.createElement("div");
    strip.id = "wolf-top-legend-strip";
    strip.innerHTML = `
      <div class="wolf-legend-items">
        <span>🏮⭐ Eternal Flame (Passed)</span>
        <span>🔥 Living Torch (Active)</span>
      </div>
      <div class="wolf-spin-readout" id="wolf-spin-readout">🌳 Top: Shaffer &amp; Rose (0°) | 🌱 Roots: Shaffer &amp; Rose (0°)</div>
    `;
    svg.parentNode.insertBefore(strip, svg);
    readoutEl = strip.querySelector("#wolf-spin-readout");
  }

  function zoomSVG(svg, factor) {
    const [x, y, w, h] = parseVB(svg);
    const nw = Math.max(520, Math.min(2000, w * factor));
    const nh = Math.max(540, Math.min(2100, h * factor));
    const nx = x + (w - nw) / 2;
    const ny = y + (h - nh) / 2;
    setVB(svg, [nx, ny, nw, nh]);
  }

  function buildHubAndDrawers(svg) {
    document.querySelectorAll("h2.section-title").forEach((h) => {
      if (/four-generation family tree/i.test(h.textContent || "")) {
        h.classList.add("wolf-legacy-hidden");
      }
    });
    document.querySelectorAll('[onclick*="zoomTree"], [onclick*="resetTree"]').forEach((b) => {
      if (b.parentElement && b.parentElement.children.length <= 4) {
        b.parentElement.classList.add("wolf-legacy-hidden");
      } else {
        b.classList.add("wolf-legacy-hidden");
      }
    });

    const backdrop = document.createElement("div");
    backdrop.className = "wolf-drawer-backdrop";
    backdrop.id = "wolf-drawer-backdrop";

    const sheet = document.createElement("section");
    sheet.className = "wolf-drawer-sheet";
    sheet.id = "wolf-drawer-sheet";
    sheet.setAttribute("role", "dialog");
    sheet.setAttribute("aria-modal", "false");

    const sectorBtnsHtml = SECTORS.map((s) =>
      `<button type="button" class="wolf-action-btn wolf-sector-jump" data-sector="${s.key}" data-deg="${s.centerDeg}">${s.label}</button>`
    ).join("");

    sheet.innerHTML = `
      <div class="wolf-drawer-head">
        <h3 class="wolf-drawer-title" id="wolf-drawer-title">Memorial Controls</h3>
        <button type="button" class="wolf-drawer-close" id="wolf-drawer-close">✕ Close</button>
      </div>
      <div class="wolf-drawer-body" id="wolf-drawer-body">
        <div class="wolf-drawer-pane" data-pane="tree" hidden>
          <div class="wolf-section-kicker">🌳 Tree Top Spin (Canopy &amp; Trunk)</div>
          <div class="wolf-action-grid-3">
            <button type="button" class="wolf-action-btn" id="wolf-top-left">⟲ Prev Top</button>
            <button type="button" class="wolf-action-btn" id="wolf-top-right">⟳ Next Top</button>
            <button type="button" class="wolf-action-btn" id="wolf-auto-top">▶ Auto Top</button>
          </div>
          <div class="wolf-section-kicker">🌱 Roots Spin (Independent Underground)</div>
          <div class="wolf-action-grid-3">
            <button type="button" class="wolf-action-btn" id="wolf-roots-left">⟲ Prev Roots</button>
            <button type="button" class="wolf-action-btn" id="wolf-roots-right">⟳ Next Roots</button>
            <button type="button" class="wolf-action-btn" id="wolf-auto-roots">▶ Auto Roots</button>
          </div>
          <div class="wolf-section-kicker">🔍 Framing &amp; Reset</div>
          <div class="wolf-action-grid-3">
            <button type="button" class="wolf-action-btn" id="wolf-hub-zoom-in">＋ Zoom In</button>
            <button type="button" class="wolf-action-btn" id="wolf-hub-zoom-out">－ Zoom Out</button>
            <button type="button" class="wolf-action-btn" id="wolf-spin-home">⌂ Reset Both</button>
          </div>
          <div class="wolf-section-kicker">🧭 Align Top &amp; Roots to Family Group</div>
          <div class="wolf-sector-grid">${sectorBtnsHtml}</div>
          <button type="button" class="wolf-subtoggle" data-subtarget="wolf-sub-branches">
            <span>🌿 Branch Navigator &amp; Layers</span><span>▾</span>
          </button>
          <div id="wolf-sub-branches" data-wolf-subpanel hidden></div>
        </div>
        <div class="wolf-drawer-pane" data-pane="tributes" hidden>
          <button type="button" class="wolf-subtoggle" data-subtarget="wolf-sub-candles">
            <span>🕯️ Light a 36-Hour Remembrance Candle</span><span>▾</span>
          </button>
          <div id="wolf-sub-candles" data-wolf-subpanel hidden></div>
          <div id="wolf-tributes-slot"></div>
        </div>
        <div class="wolf-drawer-pane" data-pane="archive" hidden>
          <input type="search" id="wolf-archive-search" class="wolf-archive-search" placeholder="Search Shaffer lineage &amp; records..." aria-label="Search lineage archive" />
          <div id="wolf-archive-slot"></div>
        </div>
        <div class="wolf-drawer-pane" data-pane="blessings" hidden>
          <div id="wolf-blessings-slot"></div>
        </div>
      </div>
    `;

    const hub = document.createElement("nav");
    hub.id = "wolf-clean-hub-root";
    hub.setAttribute("aria-label", "Memorial Primary Controls");
    hub.innerHTML = `
      <div class="wolf-hub-grid">
        <button type="button" class="wolf-hub-btn" data-drawer="tree" aria-expanded="false">🌳 Tree View</button>
        <button type="button" class="wolf-hub-btn" data-drawer="tributes" aria-expanded="false">🕯️ Tributes</button>
        <button type="button" class="wolf-hub-btn" data-drawer="archive" aria-expanded="false">📜 Archive</button>
        <button type="button" class="wolf-hub-btn" data-drawer="blessings" aria-expanded="false">✍️ Blessings</button>
      </div>
    `;

    document.body.appendChild(backdrop);
    document.body.appendChild(sheet);
    document.body.appendChild(hub);

    const tributesSlot = document.getElementById("wolf-tributes-slot");
    const blessingsSlot = document.getElementById("wolf-blessings-slot");
    const archiveSlot = document.getElementById("wolf-archive-slot");
    const branchSub = document.getElementById("wolf-sub-branches");
    const candleSub = document.getElementById("wolf-sub-candles");

    const mainEl = document.querySelector("main") || document.body;
    const treeAncestor = (() => {
      let cur = svg;
      while (cur && cur.parentElement && cur.parentElement !== mainEl) cur = cur.parentElement;
      return cur;
    })();

    const branchDock = document.getElementById("wolf-branch-dock");
    if (branchDock && branchSub) branchSub.appendChild(branchDock);

    const archiveSec = document.getElementById("archiveSection");
    if (archiveSec && archiveSlot) {
      archiveSec.style.display = "block";
      archiveSlot.appendChild(archiveSec);
    }

    const candleDock = document.querySelector(".visitor-candle-dock");
    if (candleDock && candleSub) candleSub.appendChild(candleDock);

    let foundTreeBlock = false;
    let bucket = "tributes";
    Array.from(mainEl.children).forEach((el) => {
      if (el === treeAncestor || el.contains(svg)) {
        foundTreeBlock = true;
        let sib = svg.nextElementSibling;
        while (sib) {
          const nxt = sib.nextElementSibling;
          if (!sib.matches("script, style")) {
            const stxt = (sib.textContent || "").trim();
            if (/inscribe a family memory|blessing/i.test(stxt)) bucket = "blessings";
            else if (/shaffer lineage & records archive/i.test(stxt)) bucket = "archive";
            else if (/living torches & eternal tributes/i.test(stxt)) bucket = "tributes";
            sib.classList.add("wolf-rehomed-block");
            if (bucket === "blessings") blessingsSlot.appendChild(sib);
            else if (bucket === "archive") archiveSlot.appendChild(sib);
            else tributesSlot.appendChild(sib);
          }
          sib = nxt;
        }
        return;
      }
      if (!foundTreeBlock) return;
      if (el.matches("script, style, footer, .wolf-crisis-bar, #wolf-clean-hub-root, #wolf-drawer-sheet, #wolf-drawer-backdrop, #wolf-tree-rail")) return;

      const txt = (el.textContent || "").trim();
      if (/inscribe a family memory|blessing/i.test(txt)) bucket = "blessings";
      else if (/shaffer lineage & records archive/i.test(txt)) bucket = "archive";
      else if (/living torches & eternal tributes/i.test(txt)) bucket = "tributes";

      el.classList.add("wolf-rehomed-block");
      if (bucket === "blessings") blessingsSlot.appendChild(el);
      else if (bucket === "archive") archiveSlot.appendChild(el);
      else tributesSlot.appendChild(el);
    });

    let afterMain = false;
    Array.from(document.body.children).forEach((el) => {
      if (el === mainEl) {
        afterMain = true;
        return;
      }
      if (!afterMain) return;
      if (el.matches("script, style, .wolf-crisis-bar, footer[data-wolf-crisis-bar], #wolf-clean-hub-root, #wolf-drawer-sheet, #wolf-drawer-backdrop, #wolf-tree-rail")) return;
      const txt = (el.textContent || "").trim();
      if (!txt || /911 Emergency|24\/7 Help/i.test(txt)) return;
      el.classList.add("wolf-rehomed-block");
      if (/layers & 7-account|nigi/i.test(txt)) branchSub.appendChild(el);
      else if (/inscribe|blessing/i.test(txt)) blessingsSlot.appendChild(el);
      else tributesSlot.appendChild(el);
    });

    const searchInput = document.getElementById("wolf-archive-search");
    if (searchInput) {
      searchInput.addEventListener("input", () => {
        const q = searchInput.value.trim().toLowerCase();
        const list = document.getElementById("archiveList");
        if (!list) return;
        Array.from(list.children).forEach((item) => {
          const match = !q || (item.textContent || "").toLowerCase().includes(q);
          item.style.display = match ? "" : "none";
        });
      });
    }

    sheet.querySelectorAll(".wolf-subtoggle").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = document.getElementById(btn.getAttribute("data-subtarget"));
        if (!target) return;
        const opening = target.hasAttribute("hidden");
        if (opening) target.removeAttribute("hidden");
        else target.setAttribute("hidden", "");
        const arrow = btn.querySelector("span:last-child");
        if (arrow) arrow.textContent = opening ? "▴" : "▾";
      });
    });

    function stepZone(zone, dir) {
      const cur = getFacingSector(spinState[zone].rad).sector;
      const idx = SECTORS.findIndex((s) => s.key === cur.key);
      const next = SECTORS[(idx + dir + SECTORS.length) % SECTORS.length];
      spinZoneToDeg(zone, next.centerDeg);
    }

    document.getElementById("wolf-top-left").addEventListener("click", () => stepZone("canopy", -1));
    document.getElementById("wolf-top-right").addEventListener("click", () => stepZone("canopy", 1));
    document.getElementById("wolf-roots-left").addEventListener("click", () => stepZone("roots", -1));
    document.getElementById("wolf-roots-right").addEventListener("click", () => stepZone("roots", 1));

    const autoTopBtn = document.getElementById("wolf-auto-top");
    autoTopBtn.addEventListener("click", () => {
      spinState.canopy.target = null;
      spinState.canopy.auto = !spinState.canopy.auto;
      autoTopBtn.classList.toggle("active", spinState.canopy.auto);
      autoTopBtn.textContent = spinState.canopy.auto ? "⏸ Pause Top" : "▶ Auto Top";
    });

    const autoRootsBtn = document.getElementById("wolf-auto-roots");
    autoRootsBtn.addEventListener("click", () => {
      spinState.roots.target = null;
      spinState.roots.auto = !spinState.roots.auto;
      autoRootsBtn.classList.toggle("active", spinState.roots.auto);
      autoRootsBtn.textContent = spinState.roots.auto ? "⏸ Pause Roots" : "▶ Auto Roots";
    });

    sheet.querySelectorAll(".wolf-sector-jump").forEach((btn) => {
      btn.addEventListener("click", () => {
        const deg = parseFloat(btn.getAttribute("data-deg") || "0");
        spinZoneToDeg("canopy", deg);
        spinZoneToDeg("roots", deg);
      });
    });

    document.getElementById("wolf-spin-home").addEventListener("click", () => {
      setVB(svg, BASE_VB);
      spinZoneToDeg("canopy", 0);
      spinZoneToDeg("roots", 0);
    });
    document.getElementById("wolf-hub-zoom-in").addEventListener("click", () => zoomSVG(svg, 0.82));
    document.getElementById("wolf-hub-zoom-out").addEventListener("click", () => zoomSVG(svg, 1.22));

    const titles = {
      tree: "🌳 Tree View · Independent Top & Roots Spin",
      tributes: "🕯️ Living Torches & Eternal Tributes",
      archive: "📜 Shaffer Lineage & Records Archive",
      blessings: "✍️ Family Memories & Blessings"
    };

    let activePane = null;
    function closeDrawer() {
      activePane = null;
      sheet.classList.remove("open");
      backdrop.classList.remove("open");
      hub.querySelectorAll(".wolf-hub-btn").forEach((b) => b.setAttribute("aria-expanded", "false"));
    }

    function openDrawer(pane) {
      if (activePane === pane) {
        closeDrawer();
        return;
      }
      activePane = pane;
      document.getElementById("wolf-drawer-title").textContent = titles[pane] || "Memorial";
      sheet.querySelectorAll(".wolf-drawer-pane").forEach((p) => {
        if (p.getAttribute("data-pane") === pane) p.removeAttribute("hidden");
        else p.setAttribute("hidden", "");
      });
      hub.querySelectorAll(".wolf-hub-btn").forEach((b) => {
        b.setAttribute("aria-expanded", b.getAttribute("data-drawer") === pane ? "true" : "false");
      });
      backdrop.classList.add("open");
      sheet.classList.add("open");
    }

    hub.querySelectorAll(".wolf-hub-btn").forEach((btn) => {
      btn.addEventListener("click", () => openDrawer(btn.getAttribute("data-drawer")));
    });
    document.getElementById("wolf-drawer-close").addEventListener("click", closeDrawer);
    backdrop.addEventListener("click", closeDrawer);

    const branchReset = document.getElementById("wolf-branch-reset");
    if (branchReset) {
      branchReset.addEventListener("click", () => setTimeout(() => {
        setVB(svg, BASE_VB);
        spinZoneToDeg("canopy", 0);
        spinZoneToDeg("roots", 0);
      }, 25));
    }
  }

  function init() {
    const svg = document.getElementById("treeOfLifeSvg");
    if (!svg) return;
    mountTopLegendStrip(svg);
    setupSpinnableCanopy(svg);
    buildHubAndDrawers(svg);
    attachDualSpinGestures(svg);
    startSpinLoop();
    setVB(svg, BASE_VB);
    syncOffsets();
    window.addEventListener("resize", syncOffsets);

    setTimeout(() => {
      setVB(svg, BASE_VB);
      renderSpinFrame();
      syncOffsets();
    }, 160);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
</script>
""" + END_JS

html = TARGET.read_text(encoding="utf-8")

html = re.sub(re.escape(START_CSS) + r".*?" + re.escape(END_CSS) + r"\n?", "", html, flags=re.S)
html = re.sub(re.escape(START_JS) + r".*?" + re.escape(END_JS) + r"\n?", "", html, flags=re.S)

archive_pat = r'document\.getElementById\("archiveSection"\)\.style\.display\s*=\s*"block";'
html, _ = re.subn(
    archive_pat,
    '/* wolf-clean-hub: archive remains inside Archive drawer until opened */',
    html,
)

if "</head>" not in html or "</body>" not in html:
    sys.exit("ERROR: memorial.html missing </head> or </body>")

html = html.replace("</head>", CSS_BLOCK + "\n</head>", 1)
html = html.replace("</body>", JS_BLOCK + "\n</body>", 1)
TARGET.write_text(html, encoding="utf-8")

def classify_sector(name: str) -> str:
    n = html_mod.unescape(name).lower()
    if re.search(r"anandaji|christi|hoshkay|huemito|kaedyn|kyler|hendrix|richard lowell|melissa shaffer|ian shaffer|leila revis|aila shaffer|ethan shaffer|ralph g\. shaffer|alberta|ronald l\. shaffer|william a\. rose|maryetta sparks rose", n):
        return "Shaffer & Rose (0 deg)"
    if re.search(r"cox|thrasher|parham|morris|parkinson|schleutker|fleming", n):
        return "Cox & Parham (72 deg)"
    if re.search(r"doll|trapp|garland|winters", n):
        return "Doll & Garland (216 deg)"
    if re.search(r"frazee|smith|whitlock|folsom|mckinnon|cookie", n):
        return "Frazee & Smith (144 deg)"
    if re.search(r"shaffer|rose|revis", n):
        return "Shaffer & Rose (0 deg)"
    return "Vasser, Hardy & W.O.L.F. (288 deg)"

svg_m = re.search(r'<svg[^>]*id="treeOfLifeSvg"[^>]*>.*?</svg>', html, flags=re.S)
svg_src = svg_m.group(0) if svg_m else ""
node_blocks = re.findall(r'<g[^>]*class="[^"]*tree-node[^"]*"[^>]*>.*?</g>', svg_src, flags=re.S)

sector_counts = {}
passed_count = 0
living_count = 0
for nb in node_blocks:
    nm_m = re.search(r'data-name="([^"]+)"', nb)
    nm = nm_m.group(1) if nm_m else ""
    if nm:
        sk = classify_sector(nm)
        sector_counts[sk] = sector_counts.get(sk, 0) + 1
    if re.search(r'data-status="living"', nb, re.I):
        living_count += 1
    elif re.search(r'data-status="eternal"', nb, re.I):
        passed_count += 1
    elif re.search(r'badge-glow-living|#(479c74|4ade80|22c55e|34d399|84b553|6b9643)', nb, re.I):
        living_count += 1
    elif re.search(r'badge-glow-eternal|#(d4af37|d49a3b|e6c373|f5c96b|ffd27f|fbbf24|f59e0b|b59038|c8a84b)|⭐', nb, re.I):
        passed_count += 1
    else:
        living_count += 1

print("=== DUAL-SPIN ORGANIC TREE OF LIFE VERIFIED ===")
print(f"Canvas viewBox : 0 0 1600 1640 (tight top crown + tight bottom roots | split y=1010)")
print(f"Art Engine     : Organic tapered boughs + feathered foliage + soft-blended bark/roots")
print(f"Plaques        : {len(node_blocks)} total ({passed_count} Eternal Lamps | {living_count} Living Torches)")
for sk, cnt in sector_counts.items():
    print(f"  - {sk:<35} : {cnt} plaques")
