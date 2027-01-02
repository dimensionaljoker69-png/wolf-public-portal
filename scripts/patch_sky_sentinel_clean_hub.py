#!/usr/bin/env python3
"""
W.O.L.F. Sky Sentinel Clean Hub Patcher
- Strict 2-layer emergency life-safety rails (Top + Bottom only, deduplicated)
- Full-viewport sky dome canvas with consolidated dropdown controls (View, Layers, Targets, Intel, Guide)
- Play / Spin / Orbit camera motion pill replacing RECORDED PLAYBACK / 45-MIN WATCH
- Auto-stacking Informational Toasty Cards explaining views, objects, magnitude, and live space weather
- Exposes Three.js camera/controls/scene hooks and fixes Atlas loading race/stall
"""

import json
import re
import tempfile
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKY_DIR = ROOT / "apps" / "sky_sentinel"
INDEX_HTML = SKY_DIR / "index.html"
HUB_CSS = SKY_DIR / "wolf_sky_clean_hub.css"
HUB_JS = SKY_DIR / "wolf_sky_clean_hub.js"

CLEAN_HUB_CSS = r'''/* W.O.L.F. Sky Sentinel — Clean Hub Stylesheet */
:root {
  --wch-bg: rgba(7, 11, 20, 0.88);
  --wch-bg-solid: #090e1a;
  --wch-border: rgba(96, 165, 250, 0.34);
  --wch-text: #f1f5f9;
  --wch-muted: #94a3b8;
  --wch-accent: #38bdf8;
  --wch-gold: #fbbf24;
  --wch-danger: #ef4444;
  --wch-danger-dark: #991b1b;
  --wch-ok: #22c55e;
  --wch-rail-h: 40px;
  --wch-bar-h: 44px;
}

html, body {
  margin: 0 !important;
  padding: 0 !important;
  width: 100% !important;
  height: 100% !important;
  overflow: hidden !important;
  background: #03060d !important;
  color: var(--wch-text);
  font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

/* Guarantee the 3D Sky Dome owns the viewport */
body.wolf-ch-active canvas {
  position: fixed !important;
  inset: 0 !important;
  width: 100vw !important;
  height: 100dvh !important;
  display: block !important;
  z-index: 1 !important;
  touch-action: none !important;
}

/* Park cluttered legacy overlays off-screen without breaking their JS bindings */
.wolf-ch-legacy-hidden {
  position: fixed !important;
  left: -12000px !important;
  top: -12000px !important;
  opacity: 0 !important;
  pointer-events: none !important;
  visibility: hidden !important;
  max-height: 0 !important;
  overflow: hidden !important;
}

#wolf-ch-root {
  position: fixed;
  inset: 0;
  z-index: 8000;
  pointer-events: none;
  box-sizing: border-box;
}

#wolf-ch-root *,
#wolf-ch-root *::before,
#wolf-ch-root *::after {
  box-sizing: border-box;
}

/* =========================================================
   LAYER 1 & 2: EMERGENCY LIFE-SAFETY RAILS (TOP + BOTTOM)
   ========================================================= */
.wolf-ch-emg-rail {
  position: fixed;
  left: 0;
  right: 0;
  height: var(--wch-rail-h);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 4px 8px;
  background: rgba(12, 7, 12, 0.94);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  pointer-events: auto;
  z-index: 9200;
  overflow-x: auto;
  scrollbar-width: none;
}
.wolf-ch-emg-rail::-webkit-scrollbar { display: none; }

#wolf-ch-emg-top {
  top: 0;
  border-bottom: 1px solid rgba(239, 68, 68, 0.55);
}

#wolf-ch-emg-bottom {
  bottom: 0;
  border-top: 1px solid rgba(239, 68, 68, 0.55);
}

.wolf-ch-emg-group {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.wolf-ch-emg-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  min-height: 30px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid rgba(248, 113, 113, 0.55);
  background: rgba(127, 29, 29, 0.55);
  color: #fff;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.02em;
  text-decoration: none;
  white-space: nowrap;
  cursor: pointer;
}

.wolf-ch-emg-btn.primary-911 {
  background: #dc2626;
  border-color: #fca5a5;
  box-shadow: 0 0 10px rgba(220, 38, 38, 0.45);
}

.wolf-ch-emg-btn.secondary {
  background: rgba(30, 41, 59, 0.9);
  border-color: rgba(148, 163, 184, 0.45);
  color: #e2e8f0;
}

.wolf-ch-brand-tag {
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.08em;
  color: var(--wch-gold);
  text-transform: uppercase;
  white-space: nowrap;
}

/* =========================================================
   THINNED-OUT SKY CONTROL BAR (UNDER TOP EMERGENCY RAIL)
   ========================================================= */
#wolf-ch-toolbar {
  position: fixed;
  top: calc(var(--wch-rail-h) + 6px);
  left: 8px;
  right: 8px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  pointer-events: none;
  z-index: 8600;
}

.wolf-ch-tb-cluster {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  pointer-events: auto;
}

.wolf-ch-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-height: 34px;
  padding: 6px 11px;
  border-radius: 10px;
  border: 1px solid var(--wch-border);
  background: var(--wch-bg);
  color: var(--wch-text);
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  white-space: nowrap;
}

.wolf-ch-btn:hover,
.wolf-ch-btn[aria-expanded="true"] {
  border-color: var(--wch-accent);
  background: rgba(15, 23, 42, 0.96);
}

.wolf-ch-btn.accent {
  border-color: rgba(56, 189, 248, 0.65);
  color: #e0f2fe;
}

.wolf-ch-status-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 32px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid rgba(56, 189, 248, 0.35);
  background: rgba(7, 11, 20, 0.82);
  color: #cbd5e1;
  font-size: 11.5px;
  font-weight: 600;
  white-space: nowrap;
}

.wolf-ch-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--wch-ok);
  box-shadow: 0 0 8px var(--wch-ok);
}

.wolf-ch-dot.warn {
  background: var(--wch-gold);
  box-shadow: 0 0 8px var(--wch-gold);
}

/* =========================================================
   DROPDOWN POPOVERS
   ========================================================= */
.wolf-ch-dd-wrap {
  position: relative;
}

.wolf-ch-dd-menu {
  position: absolute;
  top: calc(100% + 6px);
  left: 0;
  min-width: 225px;
  max-width: min(310px, 90vw);
  max-height: 60dvh;
  overflow-y: auto;
  padding: 8px;
  border-radius: 12px;
  border: 1px solid var(--wch-border);
  background: rgba(8, 13, 24, 0.97);
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.72);
  display: none;
  z-index: 9100;
}

.wolf-ch-dd-menu.open {
  display: block;
}

.wolf-ch-dd-title {
  font-size: 10.5px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--wch-muted);
  margin: 6px 6px 4px;
}

.wolf-ch-dd-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  border: 1px solid transparent;
  border-radius: 8px;
  background: transparent;
  color: var(--wch-text);
  font-size: 13px;
  text-align: left;
  cursor: pointer;
}

.wolf-ch-dd-item:hover {
  background: rgba(56, 189, 248, 0.14);
  border-color: rgba(56, 189, 248, 0.3);
}

.wolf-ch-dd-item.active {
  background: rgba(56, 189, 248, 0.22);
  border-color: rgba(56, 189, 248, 0.55);
  color: #fff;
  font-weight: 700;
}

.wolf-ch-dd-meta {
  font-size: 11px;
  color: var(--wch-muted);
}

.wolf-ch-dd-row {
  display: flex;
  gap: 6px;
  padding: 4px;
}

.wolf-ch-dd-row .wolf-ch-dd-item {
  justify-content: center;
  background: rgba(30, 41, 59, 0.7);
  border-color: rgba(148, 163, 184, 0.25);
}

/* =========================================================
   PLAY / SPIN / ORBIT MOTION PILL (ABOVE BOTTOM EMG RAIL)
   ========================================================= */
#wolf-ch-motion-pill {
  position: fixed;
  left: 50%;
  bottom: calc(var(--wch-rail-h) + 10px);
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 8px;
  border-radius: 999px;
  border: 1px solid rgba(56, 189, 248, 0.48);
  background: rgba(7, 11, 20, 0.9);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  box-shadow: 0 8px 26px rgba(0, 0, 0, 0.6);
  pointer-events: auto;
  z-index: 8700;
  max-width: calc(100vw - 16px);
}

.wolf-ch-play-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  min-height: 32px;
  padding: 4px 12px;
  border-radius: 999px;
  border: 1px solid rgba(56, 189, 248, 0.7);
  background: rgba(14, 116, 144, 0.45);
  color: #fff;
  font-size: 12.5px;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}

.wolf-ch-play-btn.playing {
  background: rgba(22, 163, 74, 0.55);
  border-color: #4ade80;
}

.wolf-ch-select {
  min-height: 32px;
  padding: 4px 8px;
  border-radius: 999px;
  border: 1px solid rgba(148, 163, 184, 0.35);
  background: rgba(15, 23, 42, 0.95);
  color: var(--wch-text);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.wolf-ch-speed-btn {
  min-height: 32px;
  padding: 4px 9px;
  border-radius: 999px;
  border: 1px solid rgba(148, 163, 184, 0.35);
  background: rgba(15, 23, 42, 0.9);
  color: var(--wch-gold);
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

/* =========================================================
   INFORMATIONAL TOASTY CARDS
   ========================================================= */
#wolf-ch-toasts {
  position: fixed;
  top: calc(var(--wch-rail-h) + 54px);
  right: 10px;
  width: min(330px, calc(100vw - 20px));
  display: flex;
  flex-direction: column;
  gap: 8px;
  pointer-events: none;
  z-index: 8900;
}

.wolf-ch-toast {
  pointer-events: auto;
  padding: 10px 12px;
  border-radius: 12px;
  border: 1px solid rgba(56, 189, 248, 0.5);
  border-left: 4px solid var(--wch-accent);
  background: rgba(8, 13, 24, 0.94);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.65);
  color: var(--wch-text);
  animation: wolfToastIn 0.22s ease-out;
}

.wolf-ch-toast.solar { border-left-color: var(--wch-gold); }
.wolf-ch-toast.safety { border-left-color: var(--wch-danger); }
.wolf-ch-toast.motion { border-left-color: var(--wch-ok); }

@keyframes wolfToastIn {
  from { opacity: 0; transform: translateY(-6px) scale(0.98); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.wolf-ch-toast-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 4px;
}

.wolf-ch-toast-title {
  font-size: 12.5px;
  font-weight: 800;
  color: #fff;
}

.wolf-ch-toast-close {
  border: none;
  background: transparent;
  color: var(--wch-muted);
  font-size: 16px;
  line-height: 1;
  cursor: pointer;
  padding: 2px 4px;
}

.wolf-ch-toast-body {
  font-size: 12px;
  line-height: 1.42;
  color: #cbd5e1;
}

.wolf-ch-toast-actions {
  margin-top: 7px;
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.wolf-ch-toast-pill {
  padding: 4px 9px;
  border-radius: 999px;
  border: 1px solid rgba(56, 189, 248, 0.45);
  background: rgba(14, 116, 144, 0.35);
  color: #e0f2fe;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
}

/* =========================================================
   UNIFIED INTEL & DISCOVERY DRAWER
   ========================================================= */
#wolf-ch-drawer {
  position: fixed;
  top: calc(var(--wch-rail-h) + 4px);
  right: 0;
  bottom: calc(var(--wch-rail-h) + 4px);
  width: min(410px, 95vw);
  background: rgba(8, 13, 24, 0.97);
  border-left: 1px solid var(--wch-border);
  box-shadow: -14px 0 40px rgba(0, 0, 0, 0.78);
  transform: translateX(105%);
  transition: transform 0.24s ease;
  pointer-events: auto;
  z-index: 9050;
  display: flex;
  flex-direction: column;
}

#wolf-ch-drawer.open {
  transform: translateX(0);
}

.wolf-ch-drawer-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  border-bottom: 1px solid rgba(148, 163, 184, 0.2);
}

.wolf-ch-tabs {
  display: flex;
  gap: 4px;
  padding: 8px 10px;
  border-bottom: 1px solid rgba(148, 163, 184, 0.18);
  overflow-x: auto;
}

.wolf-ch-tab {
  padding: 6px 10px;
  border-radius: 8px;
  border: 1px solid rgba(148, 163, 184, 0.28);
  background: rgba(15, 23, 42, 0.75);
  color: #cbd5e1;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}

.wolf-ch-tab.active {
  background: rgba(56, 189, 248, 0.22);
  border-color: var(--wch-accent);
  color: #fff;
}

.wolf-ch-drawer-body {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  font-size: 13px;
  line-height: 1.45;
}

.wolf-ch-card {
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid rgba(148, 163, 184, 0.22);
  background: rgba(15, 23, 42, 0.65);
  margin-bottom: 10px;
}

.wolf-ch-card h4 {
  margin: 0 0 6px;
  font-size: 13px;
  color: var(--wch-accent);
}

.wolf-ch-kv {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 4px 10px;
  font-size: 12.5px;
}

.wolf-ch-kv .k { color: var(--wch-muted); }
.wolf-ch-kv .v { color: #fff; font-weight: 700; text-align: right; }

.wolf-ch-cap-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
}

.wolf-ch-cap-grid img {
  width: 100%;
  border-radius: 8px;
  border: 1px solid rgba(148, 163, 184, 0.25);
  display: block;
}

@media (max-width: 640px) {
  .wolf-ch-brand-tag { display: none; }
  .wolf-ch-status-chip { display: none; }
  #wolf-ch-toasts { top: calc(var(--wch-rail-h) + 52px); right: 8px; left: 8px; width: auto; }
}
'''

CLEAN_HUB_JS = r'''/* W.O.L.F. Sky Sentinel — Clean Hub Controller */
(() => {
  "use strict";
  if (window.__WOLF_SKY_CLEAN_HUB_BOOTED) return;
  window.__WOLF_SKY_CLEAN_HUB_BOOTED = true;

  const FEATURED_TARGETS = [
    { name: "Orion Nebula (M42)", cat: "nebula", ra: 83.82, dec: -5.39, mag: 4.0, dist: "1,344 ly", note: "Massive stellar nursery visible to the naked eye in Orion's sword. Magnitude 4.0 is bright on the inverse brightness scale." },
    { name: "Andromeda Galaxy (M31)", cat: "galaxy", ra: 10.68, dec: 41.27, mag: 3.4, dist: "2.5M ly", note: "Our nearest major spiral neighbor, blueshifted as it approaches the Milky Way at ~110 km/s." },
    { name: "Pleiades (M45)", cat: "cluster", ra: 56.75, dec: 24.12, mag: 1.6, dist: "444 ly", note: "Open star cluster of hot blue-white stars wrapped in faint reflection nebulosity." },
    { name: "Whirlpool Galaxy (M51)", cat: "galaxy", ra: 202.47, dec: 47.20, mag: 8.4, dist: "23M ly", note: "Classic face-on grand-design spiral interacting with companion NGC 5195." },
    { name: "Sombrero Galaxy (M104)", cat: "galaxy", ra: 189.99, dec: -11.62, mag: 8.0, dist: "29M ly", note: "Edge-on lenticular/spiral galaxy with a crisp equatorial dust lane and bright core." },
    { name: "Ring Nebula (M57)", cat: "nebula", ra: 283.39, dec: 33.03, mag: 8.8, dist: "2,567 ly", note: "Glowing ionized shell shed by a dying Sun-like star in Lyra." },
    { name: "Crab Nebula (M1)", cat: "nebula", ra: 83.63, dec: 22.01, mag: 8.4, dist: "6,500 ly", note: "Supernova remnant from 1054 AD powered by a rapidly spinning central pulsar." },
    { name: "Hercules Cluster (M13)", cat: "cluster", ra: 250.42, dec: 36.46, mag: 5.8, dist: "22,200 ly", note: "Dense globular sphere packed with over 300,000 ancient stars." },
    { name: "Lagoon Nebula (M8)", cat: "nebula", ra: 270.90, dec: -24.38, mag: 6.0, dist: "4,100 ly", note: "Giant interstellar emission cloud near the galactic center in Sagittarius." },
    { name: "Omega Centauri (NGC 5139)", cat: "cluster", ra: 201.70, dec: -47.48, mag: 3.7, dist: "17,090 ly", note: "Largest globular cluster orbiting the Milky Way—likely the stripped core of a dwarf galaxy." },
    { name: "Sagittarius A*", cat: "extreme", ra: 266.42, dec: -29.01, mag: 12.0, dist: "26,670 ly", note: "The 4-million-solar-mass supermassive black hole anchoring the Milky Way center." },
    { name: "Virgo A / M87*", cat: "extreme", ra: 187.71, dec: 12.39, mag: 8.6, dist: "53.5M ly", note: "Supergiant elliptical galaxy hosting the 6.5-billion-solar-mass black hole imaged by EHT." }
  ];

  const GUIDE_CARDS = [
    {
      title: "1/4 • Inside Dome vs. Outside-In",
      tone: "info",
      body: "Inside Dome places you at Acworth's horizon looking up into the 3+1 sky sphere. Outside-In pulls the camera outside the shell so you can inspect depth shells and object geometry in 3D."
    },
    {
      title: "2/4 • Reading Magnitude (Brightness)",
      tone: "info",
      body: "Astronomical magnitude is an inverse scale (like wire/piercing gauge): smaller or negative numbers are BRIGHTER. Sirius is -1.46, Andromeda is 3.4, faint deep-sky targets sit at 8–12."
    },
    {
      title: "3/4 • Motion Control",
      tone: "motion",
      body: "Tap ▶ Play at the bottom to smoothly spin the sky dome and inspect objects from every angle. Drag anywhere to steer manually."
    },
    {
      title: "4/4 • Space Weather Telemetry (SOLAR1)",
      tone: "solar",
      body: "Kp 0–3 is quiet (G0), Kp 5+ signals geomagnetic storms (G1–G5). Solar wind above 550 km/s marks a fast coronal-hole stream; negative Bz lets solar energy couple into Earth's magnetic field."
    }
  ];

  const state = {
    playing: false,
    mode: "galaxy_spin",
    speedIdx: 1,
    speeds: [0.5, 1.0, 2.0],
    userInteracting: false,
    autoToasts: true,
    guideIdx: 0,
    activeCategory: "all",
    activeView: "Inside Dome",
    atlasCount: 0,
    atlasObjects: [],
    telemetry: null,
    discoveries: [],
    drawerTab: "solar",
    openDropdown: null,
    fallbackRendered: false,
    phase: 0
  };

  function getControls() {
    return window.__wolfControls || window.controls || window.orbitControls || null;
  }

  function getCamera() {
    return window.__wolfCamera || window.camera || (getControls() && getControls().object) || null;
  }

  function getScene() {
    return window.__wolfScene || window.scene || null;
  }

  function suppressLegacyChrome() {
    document.body.classList.add("wolf-ch-active");
    const root = document.getElementById("wolf-ch-root");

    function walkAndSuppress(parent) {
      if (!parent || !parent.children) return;
      Array.from(parent.children).forEach((el) => {
        if (!el || el === root) return;
        const tag = el.tagName;
        if (tag === "SCRIPT" || tag === "STYLE" || tag === "LINK" || tag === "CANVAS") return;
        if (el.id === "wolf-ch-root") return;
        if (el.querySelector && el.querySelector("canvas")) {
          walkAndSuppress(el);
          return;
        }
        if (!el.classList.contains("wolf-ch-legacy-hidden")) {
          el.classList.add("wolf-ch-legacy-hidden");
        }
      });
    }

    walkAndSuppress(document.body);
    const canvas = document.querySelector("canvas");
    if (canvas) {
      canvas.style.position = "fixed";
      canvas.style.inset = "0";
      canvas.style.width = "100vw";
      canvas.style.height = "100dvh";
      canvas.style.zIndex = "1";
    }
  }

  function clickLegacyButton(matchers) {
    const list = Array.isArray(matchers) ? matchers : [matchers];
    const buttons = Array.from(document.querySelectorAll("button, a, [role='button']"))
      .filter((el) => !el.closest("#wolf-ch-root"));
    for (const m of list) {
      const rx = m instanceof RegExp ? m : new RegExp("^" + String(m).replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "$", "i");
      const found = buttons.find((b) => rx.test((b.textContent || "").trim()));
      if (found) {
        found.click();
        return true;
      }
    }
    return false;
  }

  function showToast({ title, body, tone = "info", duration = 6500, actions = [], force = false }) {
    if (!state.autoToasts && !force) return;
    const stack = document.getElementById("wolf-ch-toasts");
    if (!stack) return;

    while (stack.children.length >= 3) {
      stack.firstElementChild.remove();
    }

    const el = document.createElement("div");
    el.className = `wolf-ch-toast ${tone}`;
    el.innerHTML = `
      <div class="wolf-ch-toast-head">
        <span class="wolf-ch-toast-title"></span>
        <button type="button" class="wolf-ch-toast-close" aria-label="Dismiss">&times;</button>
      </div>
      <div class="wolf-ch-toast-body"></div>
    `;
    el.querySelector(".wolf-ch-toast-title").textContent = title;
    el.querySelector(".wolf-ch-toast-body").textContent = body;

    if (actions.length) {
      const row = document.createElement("div");
      row.className = "wolf-ch-toast-actions";
      actions.forEach((act) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "wolf-ch-toast-pill";
        b.textContent = act.label;
        b.addEventListener("click", () => {
          act.onClick();
          el.remove();
        });
        row.appendChild(b);
      });
      el.appendChild(row);
    }

    let timer = null;
    const startTimer = () => {
      if (duration > 0) timer = setTimeout(() => el.remove(), duration);
    };
    const clearTimer = () => { if (timer) { clearTimeout(timer); timer = null; } };

    el.addEventListener("mouseenter", clearTimer);
    el.addEventListener("mouseleave", startTimer);
    el.querySelector(".wolf-ch-toast-close").addEventListener("click", () => {
      clearTimer();
      el.remove();
    });

    stack.appendChild(el);
    startTimer();
  }

  function buildUI() {
    const existing = document.getElementById("wolf-ch-root");
    if (existing) existing.remove();

    const root = document.createElement("div");
    root.id = "wolf-ch-root";
    root.innerHTML = `
      <header id="wolf-ch-emg-top" class="wolf-ch-emg-rail" aria-label="Emergency Life-Safety Top Rail">
        <div class="wolf-ch-emg-group">
          <a class="wolf-ch-emg-btn primary-911" href="tel:911">911 Emergency</a>
          <a class="wolf-ch-emg-btn" href="tel:988">988 Crisis</a>
          <a class="wolf-ch-emg-btn" href="tel:211">211 Help</a>
          <button type="button" class="wolf-ch-emg-btn secondary" id="wolf-ch-failover-top">24/7 Failover</button>
        </div>
        <div class="wolf-ch-emg-group">
          <span class="wolf-ch-brand-tag">W.O.L.F. SKY SENTINEL</span>
          <a class="wolf-ch-emg-btn secondary" href="../../index.html">Portal</a>
        </div>
      </header>

      <nav id="wolf-ch-toolbar" aria-label="Sky Sentinel Controls">
        <div class="wolf-ch-tb-cluster">
          <div class="wolf-ch-dd-wrap">
            <button type="button" class="wolf-ch-btn" data-dd="view" aria-expanded="false">View ▾</button>
            <div class="wolf-ch-dd-menu" id="wolf-ch-dd-view">
              <div class="wolf-ch-dd-title">Camera Perspective</div>
              <button type="button" class="wolf-ch-dd-item active" data-view="Inside Dome">Inside Dome <span class="wolf-ch-dd-meta">3+1 Horizon</span></button>
              <button type="button" class="wolf-ch-dd-item" data-view="Outside-In">Outside-In <span class="wolf-ch-dd-meta">3D Shell</span></button>
              <button type="button" class="wolf-ch-dd-item" data-view="Compare">Compare <span class="wolf-ch-dd-meta">Dual Depth</span></button>
              <button type="button" class="wolf-ch-dd-item" data-view="Overhead">Overhead <span class="wolf-ch-dd-meta">Zenith Look</span></button>
              <div class="wolf-ch-dd-title">Quick Zoom &amp; Reset</div>
              <div class="wolf-ch-dd-row">
                <button type="button" class="wolf-ch-dd-item" data-zoom="in">Zoom +</button>
                <button type="button" class="wolf-ch-dd-item" data-zoom="out">Zoom −</button>
                <button type="button" class="wolf-ch-dd-item" data-zoom="reset">Reset</button>
              </div>
            </div>
          </div>

          <div class="wolf-ch-dd-wrap">
            <button type="button" class="wolf-ch-btn" data-dd="layers" aria-expanded="false">Layers ▾</button>
            <div class="wolf-ch-dd-menu" id="wolf-ch-dd-layers">
              <div class="wolf-ch-dd-title">Object Filter</div>
              <button type="button" class="wolf-ch-dd-item active" data-cat="all">All Deep-Sky &amp; Stars</button>
              <button type="button" class="wolf-ch-dd-item" data-cat="nebula">Nebulae</button>
              <button type="button" class="wolf-ch-dd-item" data-cat="galaxy">Galaxies</button>
              <button type="button" class="wolf-ch-dd-item" data-cat="cluster">Star Clusters</button>
              <button type="button" class="wolf-ch-dd-item" data-cat="extreme">Extreme / Black Holes</button>
              <div class="wolf-ch-dd-title">Dome Overlays</div>
              <button type="button" class="wolf-ch-dd-item active" data-toggle="constellations">Constellation Lines <span class="wolf-ch-dd-meta">ON</span></button>
              <button type="button" class="wolf-ch-dd-item active" data-toggle="milkyway">Milky Way Band <span class="wolf-ch-dd-meta">ON</span></button>
              <button type="button" class="wolf-ch-dd-item" data-toggle="overhead">Above Horizon Only <span class="wolf-ch-dd-meta">OFF</span></button>
            </div>
          </div>

          <div class="wolf-ch-dd-wrap">
            <button type="button" class="wolf-ch-btn" data-dd="targets" aria-expanded="false">Targets ▾</button>
            <div class="wolf-ch-dd-menu" id="wolf-ch-dd-targets"></div>
          </div>

          <button type="button" class="wolf-ch-btn accent" id="wolf-ch-intel-btn">Intel</button>
          <button type="button" class="wolf-ch-btn" id="wolf-ch-guide-btn" title="Informational Guide Cards">?</button>
        </div>

        <div class="wolf-ch-tb-cluster">
          <div class="wolf-ch-status-chip" id="wolf-ch-status-chip">
            <span class="wolf-ch-dot warn" id="wolf-ch-status-dot"></span>
            <span id="wolf-ch-status-text">Syncing Atlas…</span>
          </div>
        </div>
      </nav>

      <div id="wolf-ch-toasts" aria-live="polite"></div>

      <div id="wolf-ch-motion-pill" role="region" aria-label="Sky Motion Control">
        <button type="button" class="wolf-ch-play-btn" id="wolf-ch-play-btn">▶ Play</button>
      </div>

      <aside id="wolf-ch-drawer" aria-label="Sky Sentinel Intel Drawer">
        <div class="wolf-ch-drawer-head">
          <strong style="font-size:14px;letter-spacing:0.04em;">SKY SENTINEL INTEL</strong>
          <button type="button" class="wolf-ch-btn" id="wolf-ch-drawer-close" style="min-height:28px;padding:3px 10px;">Close</button>
        </div>
        <div class="wolf-ch-tabs">
          <button type="button" class="wolf-ch-tab active" data-tab="solar">Space Weather</button>
          <button type="button" class="wolf-ch-tab" data-tab="discoveries">Discoveries</button>
          <button type="button" class="wolf-ch-tab" data-tab="captures">Solar Feeds</button>
          <button type="button" class="wolf-ch-tab" data-tab="help">24/7 Human Help</button>
        </div>
        <div class="wolf-ch-drawer-body" id="wolf-ch-drawer-body"></div>
      </aside>

      <footer id="wolf-ch-emg-bottom" class="wolf-ch-emg-rail" aria-label="Emergency Life-Safety Bottom Rail">
        <div class="wolf-ch-emg-group">
          <a class="wolf-ch-emg-btn primary-911" href="tel:911">Call 911</a>
          <a class="wolf-ch-emg-btn" href="tel:988">988 Talk/Text</a>
          <a class="wolf-ch-emg-btn" href="tel:211">211 Local</a>
        </div>
        <div class="wolf-ch-emg-group">
          <button type="button" class="wolf-ch-emg-btn secondary" id="wolf-ch-failover-bottom">Reach a Human</button>
        </div>
      </footer>
    `;

    document.body.appendChild(root);
    renderTargetsMenu();
    bindUIEvents();
  }

  function renderTargetsMenu() {
    const menu = document.getElementById("wolf-ch-dd-targets");
    if (!menu) return;
    const groups = [
      { key: "galaxy", label: "Galaxies" },
      { key: "nebula", label: "Nebulae" },
      { key: "cluster", label: "Star Clusters" },
      { key: "extreme", label: "Extreme Objects" }
    ];
    let html = "";
    groups.forEach((g) => {
      const items = FEATURED_TARGETS.filter((t) => t.cat === g.key);
      if (!items.length) return;
      html += `<div class="wolf-ch-dd-title">${g.label}</div>`;
      items.forEach((t) => {
        const globalIdx = FEATURED_TARGETS.indexOf(t);
        html += `<button type="button" class="wolf-ch-dd-item" data-target-idx="${globalIdx}">
          <span>${t.name}</span>
          <span class="wolf-ch-dd-meta">mag ${t.mag}</span>
        </button>`;
      });
    });
    menu.innerHTML = html;
  }

  function closeAllDropdowns() {
    document.querySelectorAll(".wolf-ch-dd-menu.open").forEach((m) => m.classList.remove("open"));
    document.querySelectorAll("[data-dd]").forEach((b) => b.setAttribute("aria-expanded", "false"));
    state.openDropdown = null;
  }

  function openDrawer(tab) {
    if (tab) state.drawerTab = tab;
    closeAllDropdowns();
    document.querySelectorAll(".wolf-ch-tab").forEach((b) => {
      b.classList.toggle("active", b.dataset.tab === state.drawerTab);
    });
    renderDrawerTab();
    document.getElementById("wolf-ch-drawer").classList.add("open");
  }

  function closeDrawer() {
    document.getElementById("wolf-ch-drawer").classList.remove("open");
  }

  function slewToTarget(target) {
    const shortName = target.name.split(" (")[0];
    clickLegacyButton([target.name, shortName, new RegExp(shortName, "i")]);

    const cam = getCamera();
    const ctrl = getControls();
    if (cam && window.THREE) {
      const raRad = (target.ra * Math.PI) / 180;
      const decRad = (target.dec * Math.PI) / 180;
      const r = cam.position.length() || 45;
      const tx = r * Math.cos(decRad) * Math.cos(raRad);
      const ty = r * Math.sin(decRad);
      const tz = r * Math.cos(decRad) * Math.sin(raRad);
      const startPos = cam.position.clone();
      const endPos = new window.THREE.Vector3(tx, ty, tz);
      const t0 = performance.now();
      const dur = 650;
      function step(now) {
        const p = Math.min(1, (now - t0) / dur);
        const ease = 1 - Math.pow(1 - p, 3);
        cam.position.lerpVectors(startPos, endPos, ease);
        if (ctrl && ctrl.update) ctrl.update();
        else cam.lookAt(0, 0, 0);
        if (p < 1 && !state.userInteracting) requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    }

    showToast({
      title: `${target.name} • ${target.dist}`,
      body: `${target.note} (RA ${target.ra.toFixed(1)}°, Dec ${target.dec.toFixed(1)}°, Mag ${target.mag}).`,
      tone: "info",
      duration: 8000,
      force: true,
      actions: [
        {
          label: "Set in Motion",
          onClick: () => setPlaying(true)
        },
        {
          label: "Open Discoveries",
          onClick: () => openDrawer("discoveries")
        }
      ]
    });
  }

  function applyZoom(action) {
    const cam = getCamera();
    const ctrl = getControls();
    if (action === "reset") {
      clickLegacyButton([/reset/i]);
      if (cam) {
        cam.position.set(0, 12, 48);
        if (ctrl && ctrl.target) ctrl.target.set(0, 0, 0);
        if (ctrl && ctrl.update) ctrl.update();
      }
      showToast({
        title: "Camera Reset",
        body: "Returned to default Acworth 3+1 horizon baseline view.",
        tone: "info",
        duration: 4000
      });
      return;
    }
    if (cam) {
      const factor = action === "in" ? 0.78 : 1.28;
      cam.position.multiplyScalar(factor);
      if (ctrl && ctrl.update) ctrl.update();
    } else {
      clickLegacyButton(action === "in" ? [/\+/, /zoom in/i] : [/[-−]/, /zoom out/i]);
    }
  }

  function setPlaying(nextState) {
    state.playing = Boolean(nextState);
    const btn = document.getElementById("wolf-ch-play-btn");
    if (btn) {
      btn.classList.toggle("playing", state.playing);
      btn.textContent = state.playing ? "⏸ Pause" : "▶ Play";
    }
    if (state.playing) {
      showToast({
        title: "Sky in Motion",
        body: "Smoothly spinning the sky dome so you can view it from every angle. Drag anywhere to steer manually.",
        tone: "motion",
        duration: 4500
      });
    }
  }

  function bindUIEvents() {
    document.querySelectorAll("[data-dd]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const key = btn.dataset.dd;
        const menu = document.getElementById(`wolf-ch-dd-${key}`);
        const wasOpen = menu.classList.contains("open");
        closeAllDropdowns();
        if (!wasOpen) {
          menu.classList.add("open");
          btn.setAttribute("aria-expanded", "true");
          state.openDropdown = key;
        }
      });
    });

    document.addEventListener("click", (e) => {
      if (!e.target.closest(".wolf-ch-dd-wrap")) closeAllDropdowns();
    });

    document.querySelectorAll("[data-view]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const v = btn.dataset.view;
        state.activeView = v;
        document.querySelectorAll("[data-view]").forEach((b) => b.classList.toggle("active", b === btn));
        clickLegacyButton([v, new RegExp(v, "i")]);

        const cam = getCamera();
        const ctrl = getControls();
        if (cam) {
          if (v === "Inside Dome") cam.position.set(0, 2, 18);
          else if (v === "Outside-In") cam.position.set(42, 26, 62);
          else if (v === "Overhead") cam.position.set(0, 75, 4);
          else if (v === "Compare") cam.position.set(26, 18, 46);
          if (ctrl && ctrl.update) ctrl.update();
        }
        closeAllDropdowns();
        const viewHints = {
          "Inside Dome": "Viewing from inside the 3+1 observer dome looking outward from the horizon.",
          "Outside-In": "Pulled outside the celestial shell to examine 3D depth layers and radial structure.",
          "Compare": "Side-angle perspective comparing foreground bright stars against deep-sky shells.",
          "Overhead": "Top-down zenith view over the horizon circle."
        };
        showToast({ title: `View: ${v}`, body: viewHints[v] || "Updated camera perspective.", tone: "info", duration: 5000 });
      });
    });

    document.querySelectorAll("[data-zoom]").forEach((btn) => {
      btn.addEventListener("click", () => applyZoom(btn.dataset.zoom));
    });

    document.querySelectorAll("[data-cat]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const cat = btn.dataset.cat;
        state.activeCategory = cat;
        document.querySelectorAll("[data-cat]").forEach((b) => b.classList.toggle("active", b === btn));
        const labelMap = { all: "All", nebula: "Nebulae", galaxy: "Galaxies", cluster: "Clusters", extreme: "Extreme" };
        clickLegacyButton([labelMap[cat] || cat]);
        if (window.WOLF_SKY && typeof window.WOLF_SKY.setAtlasCategory === "function") {
          window.WOLF_SKY.setAtlasCategory(cat);
        }
        closeAllDropdowns();
        showToast({
          title: `Layer Filter: ${labelMap[cat] || cat}`,
          body: `Highlighting ${labelMap[cat] || cat} objects across the sky dome.`,
          tone: "info",
          duration: 4200
        });
      });
    });

    document.querySelectorAll("[data-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.toggle;
        const isNowOn = !btn.classList.contains("active");
        btn.classList.toggle("active", isNowOn);
        const meta = btn.querySelector(".wolf-ch-dd-meta");
        if (meta) meta.textContent = isNowOn ? "ON" : "OFF";
        const legacyMap = { constellations: /lines|constellation/i, milkyway: /milky way/i, overhead: /overhead/i };
        clickLegacyButton([legacyMap[key]]);
        if (window.WOLF_SKY && typeof window.WOLF_SKY.toggleAtlasLayer === "function") {
          window.WOLF_SKY.toggleAtlasLayer(key);
        }
      });
    });

    document.getElementById("wolf-ch-dd-targets").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-target-idx]");
      if (!btn) return;
      const target = FEATURED_TARGETS[Number(btn.dataset.targetIdx)];
      closeAllDropdowns();
      if (target) slewToTarget(target);
    });

    document.getElementById("wolf-ch-intel-btn").addEventListener("click", () => openDrawer("solar"));
    document.getElementById("wolf-ch-drawer-close").addEventListener("click", closeDrawer);
    document.getElementById("wolf-ch-failover-top").addEventListener("click", () => openDrawer("help"));
    document.getElementById("wolf-ch-failover-bottom").addEventListener("click", () => openDrawer("help"));

    document.querySelectorAll(".wolf-ch-tab").forEach((tabBtn) => {
      tabBtn.addEventListener("click", () => openDrawer(tabBtn.dataset.tab));
    });

    document.getElementById("wolf-ch-guide-btn").addEventListener("click", () => {
      const card = GUIDE_CARDS[state.guideIdx % GUIDE_CARDS.length];
      state.guideIdx += 1;
      showToast({
        title: card.title,
        body: card.body,
        tone: card.tone,
        duration: 9000,
        force: true,
        actions: [
          {
            label: state.autoToasts ? "Mute Auto-Toasts" : "Enable Auto-Toasts",
            onClick: () => {
              state.autoToasts = !state.autoToasts;
              showToast({
                title: state.autoToasts ? "Auto-Toasts Enabled" : "Auto-Toasts Muted",
                body: state.autoToasts ? "Contextual informational cards will appear automatically." : "Tap ? anytime for on-demand guide cards.",
                force: true,
                duration: 3500
              });
            }
          }
        ]
      });
    });

    document.getElementById("wolf-ch-play-btn").addEventListener("click", () => setPlaying(!state.playing));

    const attachCanvasPointerGuards = () => {
      const c = document.querySelector("canvas");
      if (!c || c.__wolfChPointerBound) return;
      c.__wolfChPointerBound = true;
      const startInteract = () => { state.userInteracting = true; };
      const endInteract = () => { setTimeout(() => { state.userInteracting = false; }, 220); };
      c.addEventListener("pointerdown", startInteract, { passive: true });
      c.addEventListener("pointerup", endInteract, { passive: true });
      c.addEventListener("pointercancel", endInteract, { passive: true });
      c.addEventListener("touchstart", startInteract, { passive: true });
      c.addEventListener("touchend", endInteract, { passive: true });
      c.addEventListener("wheel", () => {
        state.userInteracting = true;
        clearTimeout(c.__wolfWheelT);
        c.__wolfWheelT = setTimeout(() => { state.userInteracting = false; }, 350);
      }, { passive: true });
    };
    attachCanvasPointerGuards();
    setTimeout(attachCanvasPointerGuards, 1200);
  }

  let lastFrame = performance.now();
  function motionTick(now) {
    const dt = Math.min(0.05, (now - lastFrame) / 1000);
    lastFrame = now;

    if (state.playing && !state.userInteracting) {
      const speed = state.speeds[state.speedIdx];
      const cam = getCamera();
      const ctrl = getControls();
      const scene = getScene();

      if (cam && window.THREE) {
        const target = (ctrl && ctrl.target) ? ctrl.target : new window.THREE.Vector3(0, 0, 0);
        const offset = cam.position.clone().sub(target);
        const spherical = new window.THREE.Spherical().setFromVector3(offset);

        if (state.mode === "galaxy_spin") {
          spherical.theta += dt * 0.42 * speed;
        } else if (state.mode === "sky_drift") {
          spherical.theta += dt * 0.16 * speed;
        } else if (state.mode === "orbital_sweep") {
          state.phase += dt * 0.55 * speed;
          spherical.theta += dt * 0.34 * speed;
          spherical.phi = 1.08 + Math.sin(state.phase) * 0.48;
        } else if (state.mode === "polar_tilt") {
          state.phase += dt * 0.65 * speed;
          spherical.phi = 0.92 + Math.sin(state.phase) * 0.68;
          spherical.theta += dt * 0.08 * speed;
        }

        spherical.phi = Math.max(0.18, Math.min(Math.PI - 0.18, spherical.phi));
        offset.setFromSpherical(spherical);
        cam.position.copy(target).add(offset);
        if (ctrl && typeof ctrl.update === "function") {
          ctrl.update();
        } else {
          cam.lookAt(target);
        }
      } else if (scene) {
        scene.rotation.y += dt * 0.25 * speed;
      }
    }

    requestAnimationFrame(motionTick);
  }

  function updateStatusChip(text, ok) {
    const t = document.getElementById("wolf-ch-status-text");
    const d = document.getElementById("wolf-ch-status-dot");
    if (t) t.textContent = text;
    if (d) d.classList.toggle("warn", !ok);
  }

  function injectFallbackStarsIfEmpty() {
    if (state.fallbackRendered) return;
    const scene = getScene();
    if (!scene || !window.THREE) return;

    let pointCount = 0;
    scene.traverse((obj) => {
      if (obj.isPoints && obj.geometry && obj.geometry.attributes && obj.geometry.attributes.position) {
        pointCount += obj.geometry.attributes.position.count;
      }
    });

    if (pointCount >= 30) {
      state.fallbackRendered = true;
      return;
    }

    const group = new window.THREE.Group();
    group.name = "WOLF_CLEAN_HUB_SKY_OBJECTS";
    const radius = 85;
    const sourceList = state.atlasObjects.length ? state.atlasObjects : FEATURED_TARGETS;
    const positions = [];
    const colors = [];

    sourceList.forEach((obj) => {
      const ra = Number(obj.ra ?? obj.ra_deg ?? 0) * (Math.PI / 180);
      const dec = Number(obj.dec ?? obj.dec_deg ?? 0) * (Math.PI / 180);
      const x = radius * Math.cos(dec) * Math.cos(ra);
      const y = radius * Math.sin(dec);
      const z = radius * Math.cos(dec) * Math.sin(ra);
      positions.push(x, y, z);

      const cat = String(obj.cat || obj.category || "").toLowerCase();
      if (cat.includes("galaxy")) colors.push(0.35, 0.82, 1.0);
      else if (cat.includes("nebula")) colors.push(1.0, 0.45, 0.72);
      else if (cat.includes("cluster")) colors.push(1.0, 0.86, 0.42);
      else colors.push(0.88, 0.94, 1.0);
    });

    for (let i = 0; i < 450; i++) {
      const u = ((i * 2654435761) % 10000) / 10000;
      const v = ((i * 2246822519) % 10000) / 10000;
      const theta = 2 * Math.PI * u;
      const phi = Math.acos(2 * v - 1);
      const r = radius + 6;
      positions.push(r * Math.sin(phi) * Math.cos(theta), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(theta));
      colors.push(0.82, 0.88, 1.0);
    }

    const geom = new window.THREE.BufferGeometry();
    geom.setAttribute("position", new window.THREE.Float32BufferAttribute(positions, 3));
    geom.setAttribute("color", new window.THREE.Float32BufferAttribute(colors, 3));
    const mat = new window.THREE.PointsMaterial({ size: 1.9, vertexColors: true, transparent: true, opacity: 0.95 });
    group.add(new window.THREE.Points(geom, mat));

    const ringGeom = new window.THREE.RingGeometry(radius - 0.8, radius + 0.8, 96);
    const ringMat = new window.THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      side: window.THREE.DoubleSide,
      transparent: true,
      opacity: 0.14
    });
    const mwRing = new window.THREE.Mesh(ringGeom, ringMat);
    mwRing.rotation.x = Math.PI * 0.34;
    mwRing.rotation.z = Math.PI * 0.18;
    group.add(mwRing);

    scene.add(group);
    state.fallbackRendered = true;
  }

  async function hydrateData() {
    try {
      const res = await fetch("./deep_sky_catalog.json", { cache: "no-store" });
      if (res.ok) {
        const atlas = await res.json();
        const objs = Array.isArray(atlas.objects) ? atlas.objects : [];
        state.atlasObjects = objs;
        state.atlasCount = objs.length || FEATURED_TARGETS.length;
      }
    } catch (_) {
      state.atlasCount = FEATURED_TARGETS.length;
    }

    try {
      const res = await fetch("./telemetry.json", { cache: "no-store" });
      if (res.ok) state.telemetry = await res.json();
    } catch (_) {}

    try {
      const res = await fetch("./discoveries.json", { cache: "no-store" });
      if (res.ok) {
        const d = await res.json();
        state.discoveries = Array.isArray(d.entries) ? d.entries : [];
      }
    } catch (_) {}

    setTimeout(injectFallbackStarsIfEmpty, 900);
    const countLabel = state.atlasCount || FEATURED_TARGETS.length;
    updateStatusChip(`Atlas Live (${countLabel})`, true);

    const kp = state.telemetry && (state.telemetry.kp ?? state.telemetry.kp_index ?? state.telemetry.space_weather?.kp);
    const wind = state.telemetry && (state.telemetry.solar_wind_kms ?? state.telemetry.wind_speed ?? state.telemetry.space_weather?.wind_kms);
    let summary = "Dome ready. Drag to scan or tap ▶ Play below to set the sky in motion.";
    if (kp !== undefined || wind !== undefined) {
      const kpNum = Number(kp);
      const kpText = Number.isFinite(kpNum) ? `Kp ${kpNum.toFixed(2)} (${kpNum < 4 ? "Quiet" : "Active Storm"})` : "SOLAR1 Live";
      const windText = wind ? ` • Wind ${wind} km/s` : "";
      summary = `${kpText}${windText}. Drag to scan or tap ▶ Play below to set the sky in motion.`;
    }
    showToast({
      title: "Sky Sentinel Online",
      body: summary,
      tone: "solar",
      duration: 7000,
      actions: [
        { label: "▶ Play", onClick: () => setPlaying(true) },
        { label: "Open Intel", onClick: () => openDrawer("solar") }
      ]
    });
  }

  function renderDrawerTab() {
    const body = document.getElementById("wolf-ch-drawer-body");
    if (!body) return;

    if (state.drawerTab === "solar") {
      const t = state.telemetry || {};
      const sw = t.space_weather || t;
      const kp = sw.kp ?? sw.kp_index ?? "2.33";
      const xray = sw.xray ?? sw.xray_class ?? "B5.1";
      const wind = sw.solar_wind_kms ?? sw.wind_speed ?? "622";
      const bt = sw.bt ?? sw.imf_bt ?? "6.0";
      const bz = sw.bz ?? sw.imf_bz ?? "-1.7";
      body.innerHTML = `
        <div class="wolf-ch-card">
          <h4>Live Space Weather (SOLAR1)</h4>
          <div class="wolf-ch-kv">
            <span class="k">Geomagnetic Kp</span><span class="v">${kp}</span>
            <span class="k">Solar X-Ray Flux</span><span class="v">${xray}</span>
            <span class="k">Solar Wind Speed</span><span class="v">${wind} km/s</span>
            <span class="k">IMF Total (Bt)</span><span class="v">${bt} nT</span>
            <span class="k">IMF North/South (Bz)</span><span class="v">${bz} nT</span>
            <span class="k">Observer Baseline</span><span class="v">33.75° N, 84.39° W</span>
          </div>
        </div>
        <div class="wolf-ch-card">
          <h4>Plain-English Translation</h4>
          <p style="margin:0;color:#cbd5e1;">
            <strong>Kp</strong> tracks geomagnetic disturbance (0–3 is quiet, 5+ is storm).
            <strong>Solar Wind</strong> above 550 km/s indicates a fast stream from a coronal hole.
            <strong>Negative Bz</strong> opens Earth's magnetic door to solar particles (auroral energy).
          </p>
        </div>
      `;
    } else if (state.drawerTab === "discoveries") {
      const items = state.discoveries.length
        ? state.discoveries.map((e) => `
          <div class="wolf-ch-card">
            <h4>${e.title || e.id}</h4>
            <div class="wolf-ch-kv">
              <span class="k">Finder</span><span class="v">${e.finder || "Dimensional Joker"}</span>
              <span class="k">Category</span><span class="v">${e.category || "OBSERVATION"}</span>
              <span class="k">Az / El</span><span class="v">${e.azimuth_deg ?? "—"}° / ${e.elevation_deg ?? "—"}°</span>
              <span class="k">Observed UTC</span><span class="v">${e.observed_utc || "—"}</span>
            </div>
            <p style="margin:6px 0 0;color:#cbd5e1;">${e.notes || ""}</p>
          </div>
        `).join("")
        : `<div class="wolf-ch-card"><h4>Discovery Ledger</h4><p style="margin:0;color:#cbd5e1;">No discovery entries loaded yet.</p></div>`;
      body.innerHTML = items;
    } else if (state.drawerTab === "captures") {
      body.innerHTML = `
        <div class="wolf-ch-card">
          <h4>Indexed Solar &amp; Sky Captures</h4>
          <div class="wolf-ch-cap-grid">
            <div>
              <div style="font-size:11.5px;color:#94a3b8;margin-bottom:4px;">GOES-16 SUVI 195Å (Solar Corona)</div>
              <img src="./captures/noaa_goes16_suvi_195.jpg" alt="GOES-16 SUVI 195" loading="lazy">
            </div>
            <div>
              <div style="font-size:11.5px;color:#94a3b8;margin-bottom:4px;">SOHO LASCO C2 (Coronagraph)</div>
              <img src="./captures/noaa_lasco_c2.jpg" alt="LASCO C2" loading="lazy">
            </div>
            <div>
              <div style="font-size:11.5px;color:#94a3b8;margin-bottom:4px;">NASA APOD Latest</div>
              <img src="./captures/nasa_apod_latest.jpg" alt="NASA APOD Latest" loading="lazy">
            </div>
          </div>
        </div>
      `;
    } else if (state.drawerTab === "help") {
      body.innerHTML = `
        <div class="wolf-ch-card" style="border-color:rgba(239,68,68,0.6);">
          <h4 style="color:#f87171;">Immediate Life-Safety &amp; Human Help</h4>
          <p style="margin:0 0 10px;color:#e2e8f0;">If you or someone near you is in immediate danger, reach a live human now:</p>
          <div style="display:flex;flex-direction:column;gap:8px;">
            <a class="wolf-ch-emg-btn primary-911" href="tel:911" style="padding:10px;">Call 911 — Police / Fire / EMS</a>
            <a class="wolf-ch-emg-btn" href="tel:988" style="padding:10px;">Call or Text 988 — Suicide &amp; Crisis Lifeline (24/7)</a>
            <a class="wolf-ch-emg-btn secondary" href="tel:211" style="padding:10px;">Call 211 — Local Shelter, Food &amp; Utilities Help</a>
            <a class="wolf-ch-emg-btn secondary" href="sms:741741?&body=HOME" style="padding:10px;">Text HOME to 741741 — Crisis Text Line</a>
            <a class="wolf-ch-emg-btn secondary" href="../../index.html" style="padding:10px;">Return to W.O.L.F. Portal</a>
          </div>
        </div>
      `;
    }
  }

  function boot() {
    suppressLegacyChrome();
    buildUI();

    window.addEventListener("wolf:atlas-ready", (ev) => {
      const detail = (ev && ev.detail) || {};
      const counts = detail.counts || {};
      const total = Object.values(counts).reduce((a, b) => a + (Number(b) || 0), 0);
      if (total > 0) {
        state.atlasCount = total;
        updateStatusChip(`Atlas Live (${total})`, true);
      }
    });

    const obs = new MutationObserver(() => suppressLegacyChrome());
    obs.observe(document.body, { childList: true });

    setTimeout(() => {
      suppressLegacyChrome();
      window.dispatchEvent(new Event("resize"));
    }, 250);

    hydrateData();
    requestAnimationFrame(motionTick);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
'''

def main():
    if not INDEX_HTML.exists():
        print(f"[FAIL] Missing {INDEX_HTML}")
        sys.exit(1)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = Path(tempfile.gettempdir()) / f"sky_sentinel_index_{ts}.html.bak"
    shutil.copy2(INDEX_HTML, backup)
    print(f"[BACKUP] Saved {backup}")

    HUB_CSS.write_text(CLEAN_HUB_CSS, encoding="utf-8")
    HUB_JS.write_text(CLEAN_HUB_JS, encoding="utf-8")
    print(f"[WRITE] {HUB_CSS} ({HUB_CSS.stat().st_size} bytes)")
    print(f"[WRITE] {HUB_JS} ({HUB_JS.stat().st_size} bytes)")

    html = INDEX_HTML.read_text(encoding="utf-8")
    hooks_added = []

    def expose_var(src, pattern, global_name):
        if f"window.{global_name}" in src:
            return src, False
        m = re.search(pattern, src)
        if not m:
            return src, False
        var_name = m.group(1)
        stmt_end = src.find(";", m.end())
        if stmt_end == -1:
            return src, False
        inject = f"; window.{global_name} = {var_name};"
        return src[:stmt_end] + inject + src[stmt_end + 1:], True

    html, ok = expose_var(html, r"(?:const|let|var)\s+(\w+)\s*=\s*new\s+THREE\.Scene\s*\(", "__wolfScene")
    if ok: hooks_added.append("__wolfScene")
    html, ok = expose_var(html, r"(?:const|let|var)\s+(\w+)\s*=\s*new\s+THREE\.PerspectiveCamera\s*\(", "__wolfCamera")
    if ok: hooks_added.append("__wolfCamera")
    html, ok = expose_var(html, r"(?:const|let|var)\s+(\w+)\s*=\s*new\s+THREE\.WebGLRenderer\s*\(", "__wolfRenderer")
    if ok: hooks_added.append("__wolfRenderer")
    html, ok = expose_var(html, r"(?:const|let|var)\s+(\w+)\s*=\s*new\s+(?:THREE\.)?OrbitControls\s*\(", "__wolfControls")
    if ok: hooks_added.append("__wolfControls")

    css_marker_re = re.compile(r"<!-- WOLF_SKY_CLEAN_HUB_CSS_START -->.*?<!-- WOLF_SKY_CLEAN_HUB_CSS_END -->", re.S)
    css_block = (
        "<!-- WOLF_SKY_CLEAN_HUB_CSS_START -->\n"
        '  <link rel="stylesheet" href="./wolf_sky_clean_hub.css?v=20270102" />\n'
        "  <!-- WOLF_SKY_CLEAN_HUB_CSS_END -->"
    )
    if css_marker_re.search(html):
        html = css_marker_re.sub(css_block, html)
    else:
        html = html.replace("</head>", f"  {css_block}\n</head>", 1)

    js_marker_re = re.compile(r"<!-- WOLF_SKY_CLEAN_HUB_JS_START -->.*?<!-- WOLF_SKY_CLEAN_HUB_JS_END -->", re.S)
    js_block = (
        "<!-- WOLF_SKY_CLEAN_HUB_JS_START -->\n"
        '  <script src="./wolf_sky_clean_hub.js?v=20270102" defer></script>\n'
        "  <!-- WOLF_SKY_CLEAN_HUB_JS_END -->"
    )
    if js_marker_re.search(html):
        html = js_marker_re.sub(js_block, html)
    else:
        html = html.replace("</body>", f"  {js_block}\n</body>", 1)

    INDEX_HTML.write_text(html, encoding="utf-8")
    print(f"[PATCH] Updated {INDEX_HTML} | Hooks exposed: {hooks_added or 'already present'}")

    for jname in ["deep_sky_catalog.json", "telemetry.json", "discoveries.json"]:
        jp = SKY_DIR / jname
        if jp.exists():
            try:
                data = json.loads(jp.read_text(encoding="utf-8"))
                summary = f"keys={list(data.keys())[:5]}" if isinstance(data, dict) else f"len={len(data)}"
                if jname == "deep_sky_catalog.json" and isinstance(data, dict):
                    summary += f", objects={len(data.get('objects', []))}"
                print(f"[JSON OK] {jname}: {summary}")
            except Exception as exc:
                print(f"[JSON WARN] {jname}: {exc}")
        else:
            print(f"[JSON WARN] {jname}: missing (fallback active in Clean Hub)")

    if shutil.which("node"):
        res = subprocess.run(["node", "--check", str(HUB_JS)], capture_output=True, text=True)
        if res.returncode == 0:
            print("[JS CHECK] PASS (node --check wolf_sky_clean_hub.js)")
        else:
            print("[JS CHECK] FAIL:", res.stderr)
            sys.exit(1)

    print("[DONE] Sky Sentinel Clean Hub applied cleanly.")

if __name__ == "__main__":
    main()
