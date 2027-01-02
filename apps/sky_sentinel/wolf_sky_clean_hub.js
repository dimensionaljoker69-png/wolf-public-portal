/* W.O.L.F. Sky Sentinel — Slim 2-Row Top Dropdown-Tree Controller */
(() => {
  "use strict";
  if (window.__WOLF_SKY_CLEAN_HUB_BOOTED) return;
  window.__WOLF_SKY_CLEAN_HUB_BOOTED = true;

  const FEATURED_TARGETS = [
    { name: "Andromeda Galaxy (M31)", cat: "galaxy", ra: 10.68, dec: 41.27, mag: 3.4, dist: "2.5M ly", note: "Nearest major spiral neighbor, blueshifted as it approaches the Milky Way at ~110 km/s." },
    { name: "Whirlpool Galaxy (M51)", cat: "galaxy", ra: 202.47, dec: 47.20, mag: 8.4, dist: "23M ly", note: "Classic face-on grand-design spiral interacting with companion NGC 5195." },
    { name: "Sombrero Galaxy (M104)", cat: "galaxy", ra: 189.99, dec: -11.62, mag: 8.0, dist: "29M ly", note: "Edge-on spiral with a crisp equatorial dust lane and bright core." },
    { name: "Orion Nebula (M42)", cat: "nebula", ra: 83.82, dec: -5.39, mag: 4.0, dist: "1,344 ly", note: "Massive stellar nursery visible to the naked eye in Orion's sword." },
    { name: "Ring Nebula (M57)", cat: "nebula", ra: 283.39, dec: 33.03, mag: 8.8, dist: "2,567 ly", note: "Glowing ionized shell shed by a dying Sun-like star in Lyra." },
    { name: "Crab Nebula (M1)", cat: "nebula", ra: 83.63, dec: 22.01, mag: 8.4, dist: "6,500 ly", note: "Supernova remnant from 1054 AD powered by a rapidly spinning central pulsar." },
    { name: "Lagoon Nebula (M8)", cat: "nebula", ra: 270.90, dec: -24.38, mag: 6.0, dist: "4,100 ly", note: "Giant interstellar emission cloud near the galactic center in Sagittarius." },
    { name: "Pleiades (M45)", cat: "cluster", ra: 56.75, dec: 24.12, mag: 1.6, dist: "444 ly", note: "Open star cluster of hot blue-white stars wrapped in faint reflection nebulosity." },
    { name: "Hercules Cluster (M13)", cat: "cluster", ra: 250.42, dec: 36.46, mag: 5.8, dist: "22,200 ly", note: "Dense globular sphere packed with over 300,000 ancient stars." },
    { name: "Omega Centauri (NGC 5139)", cat: "cluster", ra: 201.70, dec: -47.48, mag: 3.7, dist: "17,090 ly", note: "Largest globular cluster orbiting the Milky Way—likely a stripped dwarf galaxy core." },
    { name: "Sagittarius A*", cat: "extreme", ra: 266.42, dec: -29.01, mag: 12.0, dist: "26,670 ly", note: "The 4-million-solar-mass supermassive black hole anchoring the Milky Way center." },
    { name: "Virgo A / M87*", cat: "extreme", ra: 187.71, dec: 12.39, mag: 8.6, dist: "53.5M ly", note: "Supergiant elliptical galaxy hosting the 6.5-billion-solar-mass black hole imaged by EHT." }
  ];

  const GUIDE_CARDS = [
    {
      title: "1/4 • Inside Dome vs. Outside-In",
      tone: "info",
      body: "Inside Dome puts you at Acworth's horizon looking up into the 3+1 sky sphere. Outside-In pulls the camera outside the celestial shell to inspect 3D depth structure."
    },
    {
      title: "2/4 • Zoom & Magnitude Scale",
      tone: "info",
      body: "Pinch, scroll, or open Sky View ▾ → Zoom to zoom in and out. Astronomical magnitude is inverse (like piercing gauge): smaller or negative numbers are BRIGHTER."
    },
    {
      title: "3/4 • One-Tap Motion Control",
      tone: "motion",
      body: "Tap ▶ Play on Row 2 to smoothly spin the sky dome and inspect objects from every angle. Drag anywhere to steer manually."
    },
    {
      title: "4/4 • Space Weather (SOLAR1)",
      tone: "solar",
      body: "Kp 0–3 is quiet (G0), Kp 5+ signals geomagnetic storms. Solar wind above 550 km/s marks a fast stream; negative Bz opens Earth's magnetic field to auroral energy."
    }
  ];

  const state = {
    playing: false,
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
    skyFieldBuilt: false,
    milkyWayObj: null,
    catalogLayers: {}
  };

  const getControls = () => window.__wolfControls || window.controls || window.orbitControls || null;
  const getCamera = () => window.__wolfCamera || window.camera || (getControls() && getControls().object) || null;
  const getScene = () => window.__wolfScene || window.scene || null;

  function suppressLegacyChrome() {
    document.body.classList.add("wolf-ch-active");
    const root = document.getElementById("wolf-ch-root");
    function walk(parent) {
      if (!parent || !parent.children) return;
      Array.from(parent.children).forEach((el) => {
        if (!el || el === root || el.id === "wolf-ch-root") return;
        const tag = el.tagName;
        if (tag === "SCRIPT" || tag === "STYLE" || tag === "LINK" || tag === "CANVAS") return;
        if (el.querySelector && el.querySelector("canvas")) {
          walk(el);
          return;
        }
        if (!el.classList.contains("wolf-ch-legacy-hidden")) el.classList.add("wolf-ch-legacy-hidden");
      });
    }
    walk(document.body);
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
      if (found) { found.click(); return true; }
    }
    return false;
  }

  function configureCameraAndControls() {
    const cam = getCamera();
    const ctrl = getControls();
    if (cam) {
      cam.near = 0.1;
      cam.far = Math.max(cam.far || 1000, 2400);
      if (!Number.isFinite(cam.fov) || cam.fov < 20 || cam.fov > 100) cam.fov = 60;
      cam.updateProjectionMatrix();
    }
    if (ctrl) {
      ctrl.enableZoom = true;
      ctrl.enableRotate = true;
      ctrl.enableDamping = true;
      ctrl.dampingFactor = 0.07;
      ctrl.minDistance = 2.0;
      ctrl.maxDistance = 150.0;
      if (typeof ctrl.update === "function") ctrl.update();
    }
  }

  function showToast({ title, body, tone = "info", duration = 6200, actions = [], force = false }) {
    if (!state.autoToasts && !force) return;
    const stack = document.getElementById("wolf-ch-toasts");
    if (!stack) return;
    while (stack.children.length >= 3) stack.firstElementChild.remove();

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
        b.addEventListener("click", () => { act.onClick(); el.remove(); });
        row.appendChild(b);
      });
      el.appendChild(row);
    }

    let timer = null;
    const startTimer = () => { if (duration > 0) timer = setTimeout(() => el.remove(), duration); };
    const clearTimer = () => { if (timer) { clearTimeout(timer); timer = null; } };
    el.addEventListener("mouseenter", clearTimer);
    el.addEventListener("mouseleave", startTimer);
    el.querySelector(".wolf-ch-toast-close").addEventListener("click", () => { clearTimer(); el.remove(); });
    stack.appendChild(el);
    startTimer();
  }

  function buildTargetsTreeHtml() {
    const groups = [
      { key: "galaxy", label: "Galaxies" },
      { key: "nebula", label: "Nebulae" },
      { key: "cluster", label: "Star Clusters" },
      { key: "extreme", label: "Extreme / Black Holes" }
    ];
    return groups.map((g) => {
      const items = FEATURED_TARGETS.filter((t) => t.cat === g.key).map((t) => {
        const idx = FEATURED_TARGETS.indexOf(t);
        return `<button type="button" class="wch-leaf" data-target-idx="${idx}"><span>${t.name}</span><span class="wch-meta">m${t.mag}</span></button>`;
      }).join("");
      return `
        <div class="wch-branch">
          <button type="button" class="wch-branch-head"><span>${g.label}</span><span class="chev">▸</span></button>
          <div class="wch-branch-body">${items}</div>
        </div>
      `;
    }).join("");
  }

  function buildUI() {
    const existing = document.getElementById("wolf-ch-root");
    if (existing) existing.remove();

    const root = document.createElement("div");
    root.id = "wolf-ch-root";
    root.innerHTML = `
      <!-- ROW 1: LIFE-SAFETY & NAVIGATION (3 CLEAN ROOTS) -->
      <header id="wolf-ch-r1" class="wch-top-row" aria-label="Life-Safety and Navigation">
        <div class="wch-row-group">
          <a class="wch-pill emg-911" href="tel:911">911</a>

          <div class="wch-dd-wrap">
            <button type="button" class="wch-pill emg-help" data-dd="help" aria-expanded="false">Human Help ▾</button>
            <div class="wch-dd-menu" id="wolf-ch-dd-help">
              <div class="wch-branch open">
                <button type="button" class="wch-branch-head"><span>Crisis Lines</span><span class="chev">▸</span></button>
                <div class="wch-branch-body">
                  <a class="wch-leaf danger" href="tel:988"><span>988 Call / Text</span><span class="wch-meta">24/7</span></a>
                  <a class="wch-leaf" href="sms:741741?&body=HOME"><span>Text HOME to 741741</span><span class="wch-meta">SMS</span></a>
                </div>
              </div>
              <div class="wch-branch">
                <button type="button" class="wch-branch-head"><span>Local Aid &amp; Failover</span><span class="chev">▸</span></button>
                <div class="wch-branch-body">
                  <a class="wch-leaf" href="tel:211"><span>211 Shelter / Food / Aid</span><span class="wch-meta">Local</span></a>
                  <button type="button" class="wch-leaf" id="wolf-ch-open-failover"><span>24/7 Failover Info</span><span class="wch-meta">Open</span></button>
                </div>
              </div>
            </div>
          </div>

          <div class="wch-dd-wrap">
            <button type="button" class="wch-pill" data-dd="wolf" aria-expanded="false">W.O.L.F. ▾</button>
            <div class="wch-dd-menu" id="wolf-ch-dd-wolf">
              <a class="wch-leaf" href="../../index.html"><span>Portal Home</span><span class="wch-meta">Hub</span></a>
              <a class="wch-leaf" href="../../memorial.html"><span>Memorial Hall</span><span class="wch-meta">Tree</span></a>
              <a class="wch-leaf" href="../../marketplace.html"><span>Steel Daddies</span><span class="wch-meta">Dispatch</span></a>
            </div>
          </div>
        </div>

        <div class="wch-status">
          <span class="wch-dot warn" id="wolf-ch-status-dot"></span>
          <span id="wolf-ch-status-text">Loading Starfield…</span>
        </div>
      </header>

      <!-- ROW 2: SKY SENTINEL CONTROLS (4 CLEAN ROOTS) -->
      <nav id="wolf-ch-r2" class="wch-top-row" aria-label="Sky Sentinel Controls">
        <div class="wch-row-group">
          <div class="wch-dd-wrap">
            <button type="button" class="wch-pill" data-dd="view" aria-expanded="false">Sky View ▾</button>
            <div class="wch-dd-menu" id="wolf-ch-dd-view">
              <div class="wch-branch open">
                <button type="button" class="wch-branch-head"><span>Perspective</span><span class="chev">▸</span></button>
                <div class="wch-branch-body">
                  <button type="button" class="wch-leaf active" data-view="Inside Dome"><span>Inside Dome</span><span class="wch-meta">3+1</span></button>
                  <button type="button" class="wch-leaf" data-view="Outside-In"><span>Outside-In</span><span class="wch-meta">3D Shell</span></button>
                  <button type="button" class="wch-leaf" data-view="Compare"><span>Compare</span><span class="wch-meta">Depth</span></button>
                  <button type="button" class="wch-leaf" data-view="Overhead"><span>Overhead</span><span class="wch-meta">Zenith</span></button>
                </div>
              </div>
              <div class="wch-branch open">
                <button type="button" class="wch-branch-head"><span>Zoom</span><span class="chev">▸</span></button>
                <div class="wch-branch-body">
                  <div class="wch-inline-row">
                    <button type="button" class="wch-leaf" data-zoom="in">Zoom +</button>
                    <button type="button" class="wch-leaf" data-zoom="out">Zoom −</button>
                    <button type="button" class="wch-leaf" data-zoom="reset">Reset</button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="wch-dd-wrap">
            <button type="button" class="wch-pill" data-dd="explore" aria-expanded="false">Explore ▾</button>
            <div class="wch-dd-menu" id="wolf-ch-dd-explore">
              <div class="wch-branch open">
                <button type="button" class="wch-branch-head"><span>Filter Layer</span><span class="chev">▸</span></button>
                <div class="wch-branch-body">
                  <button type="button" class="wch-leaf active" data-cat="all"><span>All Deep-Sky &amp; Stars</span></button>
                  <button type="button" class="wch-leaf" data-cat="galaxy"><span>Galaxies</span></button>
                  <button type="button" class="wch-leaf" data-cat="nebula"><span>Nebulae</span></button>
                  <button type="button" class="wch-leaf" data-cat="cluster"><span>Star Clusters</span></button>
                  <button type="button" class="wch-leaf" data-cat="extreme"><span>Extreme / Black Holes</span></button>
                </div>
              </div>
              <div class="wch-branch">
                <button type="button" class="wch-branch-head"><span>Overlays</span><span class="chev">▸</span></button>
                <div class="wch-branch-body">
                  <button type="button" class="wch-leaf active" data-toggle="constellations"><span>Constellations</span><span class="wch-meta">ON</span></button>
                  <button type="button" class="wch-leaf active" data-toggle="milkyway"><span>Milky Way</span><span class="wch-meta">ON</span></button>
                  <button type="button" class="wch-leaf" data-toggle="overhead"><span>Above Horizon</span><span class="wch-meta">OFF</span></button>
                </div>
              </div>
              <div class="wch-branch">
                <button type="button" class="wch-branch-head"><span>Jump to Target</span><span class="chev">▸</span></button>
                <div class="wch-branch-body" id="wolf-ch-targets-tree">${buildTargetsTreeHtml()}</div>
              </div>
            </div>
          </div>

          <button type="button" class="wch-pill play-btn" id="wolf-ch-play-btn">▶ Play</button>

          <div class="wch-dd-wrap">
            <button type="button" class="wch-pill" data-dd="intel" aria-expanded="false">Intel ▾</button>
            <div class="wch-dd-menu align-right" id="wolf-ch-dd-intel">
              <div class="wch-branch open">
                <button type="button" class="wch-branch-head"><span>Live Feeds</span><span class="chev">▸</span></button>
                <div class="wch-branch-body">
                  <button type="button" class="wch-leaf" data-open-tab="solar"><span>Space Weather (SOLAR1)</span><span class="wch-meta">Live</span></button>
                  <button type="button" class="wch-leaf" data-open-tab="captures"><span>Solar Captures</span><span class="wch-meta">3 Feeds</span></button>
                  <button type="button" class="wch-leaf" data-open-tab="discoveries"><span>Discovery Ledger</span><span class="wch-meta">Log</span></button>
                </div>
              </div>
              <div class="wch-branch open">
                <button type="button" class="wch-branch-head"><span>Guide Cards</span><span class="chev">▸</span></button>
                <div class="wch-branch-body">
                  <button type="button" class="wch-leaf" id="wolf-ch-next-guide"><span>Next Toasty Card (?)</span><span class="wch-meta">Info</span></button>
                  <button type="button" class="wch-leaf" id="wolf-ch-mute-toasts"><span>Auto-Toasts</span><span class="wch-meta">ON</span></button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </nav>

      <!-- INFORMATIONAL TOASTY CARDS -->
      <div id="wolf-ch-toasts" aria-live="polite"></div>

      <!-- UNIFIED INTEL / DISCOVERY / HUMAN-HELP DRAWER -->
      <aside id="wolf-ch-drawer" aria-label="Sky Sentinel Intel Drawer">
        <div class="wolf-ch-drawer-head">
          <strong style="font-size:14px;letter-spacing:0.04em;">SKY SENTINEL INTEL</strong>
          <button type="button" class="wch-pill" id="wolf-ch-drawer-close">Close</button>
        </div>
        <div class="wolf-ch-tabs">
          <button type="button" class="wolf-ch-tab active" data-tab="solar">Space Weather</button>
          <button type="button" class="wolf-ch-tab" data-tab="discoveries">Discoveries</button>
          <button type="button" class="wolf-ch-tab" data-tab="captures">Solar Feeds</button>
          <button type="button" class="wolf-ch-tab" data-tab="help">24/7 Human Help</button>
        </div>
        <div class="wolf-ch-drawer-body" id="wolf-ch-drawer-body"></div>
      </aside>
    `;

    document.body.appendChild(root);
    bindUIEvents();
  }

  function closeAllDropdowns() {
    document.querySelectorAll(".wch-dd-menu.open").forEach((m) => m.classList.remove("open"));
    document.querySelectorAll("[data-dd]").forEach((b) => b.setAttribute("aria-expanded", "false"));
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
        body: "Smoothly spinning the sky dome so you can view stars and galaxies from any angle. Drag anywhere to steer manually.",
        tone: "motion",
        duration: 4500
      });
    }
  }

  function applyZoom(action) {
    const cam = getCamera();
    const ctrl = getControls();
    configureCameraAndControls();

    if (action === "reset") {
      clickLegacyButton([/reset/i]);
      if (cam) {
        cam.fov = 60;
        cam.position.set(0, 12, 46);
        cam.updateProjectionMatrix();
        if (ctrl && ctrl.target) ctrl.target.set(0, 0, 0);
        if (ctrl && ctrl.update) ctrl.update();
      }
      showToast({ title: "View Reset", body: "Returned to default Acworth 3+1 horizon view.", duration: 3500 });
      return;
    }

    if (!cam) {
      clickLegacyButton(action === "in" ? [/\+/, /zoom in/i] : [/[-−]/, /zoom out/i]);
      return;
    }

    const target = (ctrl && ctrl.target) ? ctrl.target : new window.THREE.Vector3(0, 0, 0);
    const offset = cam.position.clone().sub(target);
    const dist = offset.length();

    if (state.activeView === "Inside Dome" || dist < 24) {
      cam.fov = action === "in" ? Math.max(20, (cam.fov || 60) * 0.82) : Math.min(95, (cam.fov || 60) * 1.22);
      cam.updateProjectionMatrix();
      if (dist > 0.01) {
        offset.setLength(action === "in" ? Math.max(3, dist * 0.88) : Math.min(60, dist * 1.14));
        cam.position.copy(target).add(offset);
      }
    } else {
      offset.setLength(action === "in" ? Math.max(12, dist * 0.78) : Math.min(145, dist * 1.26));
      cam.position.copy(target).add(offset);
      if (cam.fov !== 60) { cam.fov = 60; cam.updateProjectionMatrix(); }
    }
    if (ctrl && typeof ctrl.update === "function") ctrl.update();
  }

  function slewToTarget(target) {
    const shortName = target.name.split(" (")[0];
    clickLegacyButton([target.name, shortName, new RegExp(shortName, "i")]);

    const cam = getCamera();
    const ctrl = getControls();
    if (cam && window.THREE) {
      const raRad = (target.ra * Math.PI) / 180;
      const decRad = (target.dec * Math.PI) / 180;
      const r = Math.max(8, cam.position.length() || 42);
      const startPos = cam.position.clone();
      const endPos = new window.THREE.Vector3(
        r * Math.cos(decRad) * Math.cos(raRad),
        r * Math.sin(decRad),
        r * Math.cos(decRad) * Math.sin(raRad)
      );
      const t0 = performance.now();
      const step = (now) => {
        const p = Math.min(1, (now - t0) / 650);
        const ease = 1 - Math.pow(1 - p, 3);
        cam.position.lerpVectors(startPos, endPos, ease);
        if (ctrl && ctrl.update) ctrl.update();
        else cam.lookAt(0, 0, 0);
        if (p < 1 && !state.userInteracting) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }

    showToast({
      title: `${target.name} • ${target.dist}`,
      body: `${target.note} (RA ${target.ra.toFixed(1)}°, Dec ${target.dec.toFixed(1)}°, Mag ${target.mag}).`,
      tone: "info",
      duration: 7800,
      force: true,
      actions: [
        { label: "▶ Play", onClick: () => setPlaying(true) },
        { label: "Discoveries", onClick: () => openDrawer("discoveries") }
      ]
    });
  }

  function applyCategoryFilterToCleanLayers(cat) {
    Object.keys(state.catalogLayers).forEach((key) => {
      if (state.catalogLayers[key]) state.catalogLayers[key].visible = (cat === "all" || key === cat);
    });
  }

  function bindUIEvents() {
    document.querySelectorAll("[data-dd]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const menu = document.getElementById(`wolf-ch-dd-${btn.dataset.dd}`);
        const wasOpen = menu.classList.contains("open");
        closeAllDropdowns();
        if (!wasOpen) {
          menu.classList.add("open");
          btn.setAttribute("aria-expanded", "true");
        }
      });
    });

    // Nested branch expand/collapse inside dropdown trees
    document.getElementById("wolf-ch-root").addEventListener("click", (e) => {
      const head = e.target.closest(".wch-branch-head");
      if (head) {
        e.stopPropagation();
        head.parentElement.classList.toggle("open");
        return;
      }
      const tgt = e.target.closest("[data-target-idx]");
      if (tgt) {
        const target = FEATURED_TARGETS[Number(tgt.dataset.targetIdx)];
        closeAllDropdowns();
        if (target) slewToTarget(target);
      }
    });

    document.addEventListener("click", (e) => {
      if (!e.target.closest(".wch-dd-wrap")) closeAllDropdowns();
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
          cam.fov = 60;
          if (v === "Inside Dome") cam.position.set(0, 2, 16);
          else if (v === "Outside-In") cam.position.set(44, 28, 68);
          else if (v === "Overhead") cam.position.set(0, 82, 4);
          else if (v === "Compare") cam.position.set(28, 18, 50);
          cam.updateProjectionMatrix();
          if (ctrl && ctrl.update) ctrl.update();
        }
        closeAllDropdowns();
        const hints = {
          "Inside Dome": "Inside the 3+1 horizon dome looking outward. Pinch or open Sky View → Zoom to magnify.",
          "Outside-In": "Pulled outside the celestial shell to inspect 3D star and deep-sky depth.",
          "Compare": "Side-angle perspective comparing foreground anchor stars with deep-sky layers.",
          "Overhead": "Top-down zenith view over the horizon circle."
        };
        showToast({ title: `View: ${v}`, body: hints[v] || "Updated perspective.", duration: 4800 });
      });
    });

    document.querySelectorAll("[data-zoom]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        applyZoom(btn.dataset.zoom);
      });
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
        applyCategoryFilterToCleanLayers(cat);
        closeAllDropdowns();
        showToast({ title: `Layer: ${labelMap[cat] || cat}`, body: `Filtering sky objects to ${labelMap[cat] || cat}.`, duration: 3800 });
      });
    });

    document.querySelectorAll("[data-toggle]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const key = btn.dataset.toggle;
        const on = !btn.classList.contains("active");
        btn.classList.toggle("active", on);
        const meta = btn.querySelector(".wch-meta");
        if (meta) meta.textContent = on ? "ON" : "OFF";
        const legacyMap = { constellations: /lines|constellation/i, milkyway: /milky way/i, overhead: /overhead/i };
        clickLegacyButton([legacyMap[key]]);
        if (window.WOLF_SKY && typeof window.WOLF_SKY.toggleAtlasLayer === "function") {
          window.WOLF_SKY.toggleAtlasLayer(key);
        }
        if (key === "milkyway" && state.milkyWayObj) state.milkyWayObj.visible = on;
      });
    });

    document.getElementById("wolf-ch-play-btn").addEventListener("click", () => setPlaying(!state.playing));
    document.getElementById("wolf-ch-drawer-close").addEventListener("click", closeDrawer);
    document.getElementById("wolf-ch-open-failover").addEventListener("click", () => openDrawer("help"));

    document.querySelectorAll("[data-open-tab]").forEach((btn) => {
      btn.addEventListener("click", () => openDrawer(btn.dataset.openTab));
    });
    document.querySelectorAll(".wolf-ch-tab").forEach((tabBtn) => {
      tabBtn.addEventListener("click", () => openDrawer(tabBtn.dataset.tab));
    });

    document.getElementById("wolf-ch-next-guide").addEventListener("click", () => {
      const card = GUIDE_CARDS[state.guideIdx % GUIDE_CARDS.length];
      state.guideIdx += 1;
      closeAllDropdowns();
      showToast({ title: card.title, body: card.body, tone: card.tone, duration: 8500, force: true });
    });

    document.getElementById("wolf-ch-mute-toasts").addEventListener("click", (e) => {
      e.stopPropagation();
      state.autoToasts = !state.autoToasts;
      const meta = e.currentTarget.querySelector(".wch-meta");
      if (meta) meta.textContent = state.autoToasts ? "ON" : "MUTED";
      showToast({
        title: state.autoToasts ? "Auto-Toasts ON" : "Auto-Toasts Muted",
        body: state.autoToasts ? "Informational cards will appear automatically." : "Open Intel ▾ → Guide Cards anytime for help.",
        force: true,
        duration: 3200
      });
    });

    // Pointer / pinch / wheel guards so manual drag & zoom always win
    const attachCanvasGuards = () => {
      const c = document.querySelector("canvas");
      if (!c || c.__wolfChPointerBound) return;
      c.__wolfChPointerBound = true;
      let pinchDist = null;
      const start = () => { state.userInteracting = true; };
      const end = () => { pinchDist = null; setTimeout(() => { state.userInteracting = false; }, 220); };
      c.addEventListener("pointerdown", start, { passive: true });
      c.addEventListener("pointerup", end, { passive: true });
      c.addEventListener("pointercancel", end, { passive: true });
      c.addEventListener("touchstart", (ev) => {
        start();
        if (ev.touches.length === 2) {
          pinchDist = Math.hypot(
            ev.touches[0].clientX - ev.touches[1].clientX,
            ev.touches[0].clientY - ev.touches[1].clientY
          );
        }
      }, { passive: true });
      c.addEventListener("touchmove", (ev) => {
        if (ev.touches.length === 2 && pinchDist !== null && state.activeView === "Inside Dome") {
          const d = Math.hypot(
            ev.touches[0].clientX - ev.touches[1].clientX,
            ev.touches[0].clientY - ev.touches[1].clientY
          );
          const cam = getCamera();
          if (cam && Math.abs(d - pinchDist) > 3) {
            cam.fov = Math.max(20, Math.min(95, (cam.fov || 60) - (d - pinchDist) * 0.14));
            cam.updateProjectionMatrix();
            pinchDist = d;
          }
        }
      }, { passive: true });
      c.addEventListener("touchend", end, { passive: true });
      c.addEventListener("wheel", (ev) => {
        state.userInteracting = true;
        clearTimeout(c.__wolfWheelT);
        c.__wolfWheelT = setTimeout(() => { state.userInteracting = false; }, 300);
        if (state.activeView === "Inside Dome") {
          const cam = getCamera();
          if (cam) {
            cam.fov = Math.max(20, Math.min(95, (cam.fov || 60) + (ev.deltaY > 0 ? 3.5 : -3.5)));
            cam.updateProjectionMatrix();
          }
        }
      }, { passive: true });
    };
    attachCanvasGuards();
    setTimeout(attachCanvasGuards, 1200);
  }

  let lastFrame = performance.now();
  function motionTick(now) {
    const dt = Math.min(0.05, (now - lastFrame) / 1000);
    lastFrame = now;
    if (state.playing && !state.userInteracting) {
      const cam = getCamera();
      const ctrl = getControls();
      const scene = getScene();
      if (cam && window.THREE) {
        const target = (ctrl && ctrl.target) ? ctrl.target : new window.THREE.Vector3(0, 0, 0);
        const offset = cam.position.clone().sub(target);
        const spherical = new window.THREE.Spherical().setFromVector3(offset);
        spherical.theta += dt * 0.34;
        spherical.phi = Math.max(0.18, Math.min(Math.PI - 0.18, spherical.phi));
        offset.setFromSpherical(spherical);
        cam.position.copy(target).add(offset);
        if (ctrl && typeof ctrl.update === "function") ctrl.update();
        else cam.lookAt(target);
      } else if (scene) {
        scene.rotation.y += dt * 0.24;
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

  function makeStarTexture() {
    const c = document.createElement("canvas");
    c.width = 64;
    c.height = 64;
    const ctx = c.getContext("2d");
    const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, "rgba(255,255,255,1)");
    g.addColorStop(0.28, "rgba(235,246,255,0.88)");
    g.addColorStop(0.65, "rgba(147,197,253,0.22)");
    g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 64, 64);
    const tex = new window.THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    return tex;
  }

  function injectRichSkyField() {
    if (state.skyFieldBuilt) return;
    const scene = getScene();
    if (!scene || !window.THREE) return;

    configureCameraAndControls();
    const starTex = makeStarTexture();
    const group = new window.THREE.Group();
    group.name = "WOLF_CLEAN_HUB_RICH_SKY_FIELD";

    let seed = 1387719;
    const rand = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const palette = [
      [0.68, 0.82, 1.00], [0.86, 0.92, 1.00], [1.00, 0.98, 0.94], [1.00, 0.90, 0.72], [1.00, 0.76, 0.56]
    ];

    const addStarLayer = (count, rMin, rSpan, size, opacity, dimMin) => {
      const pos = [];
      const col = [];
      for (let i = 0; i < count; i++) {
        const theta = 2 * Math.PI * rand();
        const phi = Math.acos(2 * rand() - 1);
        const r = rMin + rand() * rSpan;
        pos.push(r * Math.sin(phi) * Math.cos(theta), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(theta));
        const c = palette[Math.floor(rand() * palette.length)];
        const d = dimMin + rand() * (1 - dimMin);
        col.push(c[0] * d, c[1] * d, c[2] * d);
      }
      const geo = new window.THREE.BufferGeometry();
      geo.setAttribute("position", new window.THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute("color", new window.THREE.Float32BufferAttribute(col, 3));
      const mat = new window.THREE.PointsMaterial({
        size, map: starTex, vertexColors: true, transparent: true, opacity, depthWrite: false, blending: window.THREE.AdditiveBlending
      });
      group.add(new window.THREE.Points(geo, mat));
    };

    // 2,400 faint stars + 420 bright anchor stars
    addStarLayer(2400, 104, 14, 1.5, 0.9, 0.52);
    addStarLayer(420, 96, 8, 3.2, 1.0, 0.85);

    // 1,100 Milky Way river stars
    const mwPos = [];
    const mwCol = [];
    for (let i = 0; i < 1100; i++) {
      const lon = rand() * Math.PI * 2;
      const lat = (rand() - 0.5) * (rand() - 0.5) * 0.65 + Math.sin(lon * 2.0) * 0.04;
      const r = 100 + rand() * 6;
      mwPos.push(r * Math.cos(lat) * Math.cos(lon), r * Math.sin(lat), r * Math.cos(lat) * Math.sin(lon));
      const t = 0.48 + rand() * 0.45;
      mwCol.push(0.55 * t, 0.76 * t, 1.0 * t);
    }
    const mwGeo = new window.THREE.BufferGeometry();
    mwGeo.setAttribute("position", new window.THREE.Float32BufferAttribute(mwPos, 3));
    mwGeo.setAttribute("color", new window.THREE.Float32BufferAttribute(mwCol, 3));
    const mwPoints = new window.THREE.Points(mwGeo, new window.THREE.PointsMaterial({
      size: 2.0, map: starTex, vertexColors: true, transparent: true, opacity: 0.72, depthWrite: false, blending: window.THREE.AdditiveBlending
    }));
    mwPoints.rotation.x = Math.PI * 0.34;
    mwPoints.rotation.z = Math.PI * 0.18;
    group.add(mwPoints);
    state.milkyWayObj = mwPoints;

    // All 134 catalog deep-sky objects grouped by category
    const sourceList = state.atlasObjects.length ? state.atlasObjects : FEATURED_TARGETS;
    const maxRa = sourceList.reduce((mx, o) => Math.max(mx, Number(o.ra ?? o.ra_deg ?? 0) || 0), 0);
    const raScale = (maxRa > 0 && maxRa <= 24.5) ? 15.0 : 1.0;

    const buckets = {
      galaxy: { pos: [], col: [0.32, 0.86, 1.00] },
      nebula: { pos: [], col: [1.00, 0.42, 0.78] },
      cluster: { pos: [], col: [1.00, 0.86, 0.38] },
      extreme: { pos: [], col: [0.80, 0.52, 1.00] }
    };

    sourceList.forEach((obj) => {
      const ra = ((Number(obj.ra ?? obj.ra_deg ?? 0) || 0) * raScale * Math.PI) / 180;
      const dec = ((Number(obj.dec ?? obj.dec_deg ?? 0) || 0) * Math.PI) / 180;
      const r = 88;
      const rawCat = String(obj.cat || obj.category || obj.type || "").toLowerCase();
      let key = "cluster";
      if (rawCat.includes("galax")) key = "galaxy";
      else if (rawCat.includes("nebul")) key = "nebula";
      else if (rawCat.includes("extreme") || rawCat.includes("black") || rawCat.includes("quasar") || rawCat.includes("pulsar")) key = "extreme";
      buckets[key].pos.push(r * Math.cos(dec) * Math.cos(ra), r * Math.sin(dec), r * Math.cos(dec) * Math.sin(ra));
    });

    Object.keys(buckets).forEach((key) => {
      const b = buckets[key];
      if (!b.pos.length) return;
      const geo = new window.THREE.BufferGeometry();
      geo.setAttribute("position", new window.THREE.Float32BufferAttribute(b.pos, 3));
      const pts = new window.THREE.Points(geo, new window.THREE.PointsMaterial({
        size: 5.5, map: starTex, color: new window.THREE.Color(b.col[0], b.col[1], b.col[2]),
        transparent: true, opacity: 0.98, depthWrite: false, blending: window.THREE.AdditiveBlending
      }));
      group.add(pts);
      state.catalogLayers[key] = pts;
    });

    scene.add(group);
    state.skyFieldBuilt = true;
    applyCategoryFilterToCleanLayers(state.activeCategory);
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
    } catch (_) { state.atlasCount = FEATURED_TARGETS.length; }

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

    injectRichSkyField();
    setTimeout(injectRichSkyField, 700);
    updateStatusChip(`${state.atlasCount || FEATURED_TARGETS.length} DSOs • 3,900+ Stars`, true);

    const sw = (state.telemetry && state.telemetry.space_weather) || state.telemetry || {};
    const kp = sw.kp ?? sw.kp_index;
    const wind = sw.solar_wind_kms ?? sw.wind_speed;
    let body = "Full sky dome loaded. Drag to scan, pinch to zoom, or tap ▶ Play on Row 2 to spin.";
    if (kp !== undefined || wind !== undefined) {
      const kpNum = Number(kp);
      const kpText = Number.isFinite(kpNum) ? `Kp ${kpNum.toFixed(2)} (${kpNum < 4 ? "Quiet" : "Storm"})` : "SOLAR1 Live";
      const windText = wind ? ` • Wind ${wind} km/s` : "";
      body = `${kpText}${windText}. Pinch to zoom or tap ▶ Play on Row 2 to set the sky in motion.`;
    }
    showToast({
      title: "Sky Sentinel Online",
      body,
      tone: "solar",
      duration: 6200,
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
      const sw = (state.telemetry && state.telemetry.space_weather) || state.telemetry || {};
      body.innerHTML = `
        <div class="wolf-ch-card">
          <h4>Live Space Weather (SOLAR1)</h4>
          <div class="wolf-ch-kv">
            <span class="k">Geomagnetic Kp</span><span class="v">${sw.kp ?? sw.kp_index ?? "2.33"}</span>
            <span class="k">Solar X-Ray Flux</span><span class="v">${sw.xray ?? sw.xray_class ?? "B5.1"}</span>
            <span class="k">Solar Wind Speed</span><span class="v">${sw.solar_wind_kms ?? sw.wind_speed ?? "622"} km/s</span>
            <span class="k">IMF Total (Bt)</span><span class="v">${sw.bt ?? sw.imf_bt ?? "6.0"} nT</span>
            <span class="k">IMF North/South (Bz)</span><span class="v">${sw.bz ?? sw.imf_bz ?? "-1.7"} nT</span>
            <span class="k">Observer Baseline</span><span class="v">33.75° N, 84.39° W</span>
          </div>
        </div>
        <div class="wolf-ch-card">
          <h4>Plain-English Guide</h4>
          <p style="margin:0;color:#cbd5e1;">
            <strong>Kp</strong> tracks geomagnetic activity (0–3 quiet, 5+ storm).
            <strong>Solar Wind</strong> above 550 km/s marks a fast coronal-hole stream.
            <strong>Negative Bz</strong> opens Earth's magnetic door to solar particles.
          </p>
        </div>`;
    } else if (state.drawerTab === "discoveries") {
      body.innerHTML = state.discoveries.length ? state.discoveries.map((e) => `
        <div class="wolf-ch-card">
          <h4>${e.title || e.id}</h4>
          <div class="wolf-ch-kv">
            <span class="k">Finder</span><span class="v">${e.finder || "Dimensional Joker"}</span>
            <span class="k">Category</span><span class="v">${e.category || "OBSERVATION"}</span>
            <span class="k">Az / El</span><span class="v">${e.azimuth_deg ?? "—"}° / ${e.elevation_deg ?? "—"}°</span>
            <span class="k">Observed UTC</span><span class="v">${e.observed_utc || "—"}</span>
          </div>
          <p style="margin:6px 0 0;color:#cbd5e1;">${e.notes || ""}</p>
        </div>`).join("")
        : `<div class="wolf-ch-card"><h4>Discovery Ledger</h4><p style="margin:0;color:#cbd5e1;">No discovery entries loaded yet.</p></div>`;
    } else if (state.drawerTab === "captures") {
      body.innerHTML = `
        <div class="wolf-ch-card">
          <h4>Indexed Solar &amp; Sky Captures</h4>
          <div class="wolf-ch-cap-grid">
            <div><div style="font-size:11.5px;color:#94a3b8;margin-bottom:4px;">GOES-16 SUVI 195Å</div><img src="./captures/noaa_goes16_suvi_195.jpg" alt="GOES-16 SUVI 195" loading="lazy"></div>
            <div><div style="font-size:11.5px;color:#94a3b8;margin-bottom:4px;">SOHO LASCO C2</div><img src="./captures/noaa_lasco_c2.jpg" alt="LASCO C2" loading="lazy"></div>
            <div><div style="font-size:11.5px;color:#94a3b8;margin-bottom:4px;">NASA APOD Latest</div><img src="./captures/nasa_apod_latest.jpg" alt="NASA APOD Latest" loading="lazy"></div>
          </div>
        </div>`;
    } else if (state.drawerTab === "help") {
      body.innerHTML = `
        <div class="wolf-ch-card" style="border-color:rgba(239,68,68,0.6);">
          <h4 style="color:#f87171;">24/7 Life-Safety &amp; Human Help</h4>
          <div style="display:flex;flex-direction:column;gap:8px;margin-top:8px;">
            <a class="wch-leaf danger" href="tel:911"><span>Call 911 — Police / Fire / EMS</span><span class="wch-meta">Now</span></a>
            <a class="wch-leaf danger" href="tel:988"><span>988 — Suicide &amp; Crisis Lifeline</span><span class="wch-meta">24/7</span></a>
            <a class="wch-leaf" href="tel:211"><span>211 — Shelter, Food &amp; Utilities</span><span class="wch-meta">Local</span></a>
            <a class="wch-leaf" href="sms:741741?&body=HOME"><span>Text HOME to 741741</span><span class="wch-meta">SMS</span></a>
            <a class="wch-leaf" href="../../index.html"><span>Return to W.O.L.F. Portal</span><span class="wch-meta">Hub</span></a>
          </div>
        </div>`;
    }
  }

  function boot() {
    suppressLegacyChrome();
    buildUI();
    configureCameraAndControls();

    window.addEventListener("wolf:atlas-ready", (ev) => {
      const counts = (ev && ev.detail && ev.detail.counts) || {};
      const total = Object.values(counts).reduce((a, b) => a + (Number(b) || 0), 0);
      if (total > 0) {
        state.atlasCount = total;
        updateStatusChip(`${total} DSOs • 3,900+ Stars`, true);
      }
    });

    new MutationObserver(() => suppressLegacyChrome()).observe(document.body, { childList: true });

    setTimeout(() => {
      suppressLegacyChrome();
      configureCameraAndControls();
      window.dispatchEvent(new Event("resize"));
    }, 250);

    hydrateData();
    requestAnimationFrame(motionTick);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
