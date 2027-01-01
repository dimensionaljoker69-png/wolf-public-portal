(function () {
  function getBackSide() {
    if (window.THREE && typeof window.THREE.BackSide === "number") {
      return window.THREE.BackSide;
    }
    return 1;
  }

  function applyDomeInversion() {
    const cam = window.camera;
    const ctrl = window.controls;
    const dome = window.domeMesh || window.skyDome || window.celestialDome;

    if (dome && dome.scale && typeof dome.scale.set === "function") {
      dome.scale.set(-1, 1, 1);
      if (dome.material) {
        dome.material.side = getBackSide();
        dome.material.needsUpdate = true;
      }
    }

    if (cam && cam.position && typeof cam.position.set === "function") {
      cam.position.set(0, 0, 0.01);
      cam.fov = 70;
      if (typeof cam.updateProjectionMatrix === "function") {
        cam.updateProjectionMatrix();
      }
    }

    if (ctrl) {
      ctrl.enablePan = false;
      ctrl.minDistance = 0.01;
      ctrl.maxDistance = 0.01;
      ctrl.rotateSpeed = -0.45;
      if (typeof ctrl.update === "function") {
        ctrl.update();
      }
    }
  }

  function loadTelemetry(drawer) {
    if (window.wolfTelemetryData) {
      drawer.textContent =
        typeof window.wolfTelemetryData === "string"
          ? window.wolfTelemetryData
          : JSON.stringify(window.wolfTelemetryData, null, 2);
      return;
    }

    if (window.location.protocol === "file:") {
      drawer.textContent = "Offline mode: no inline telemetry payload attached.";
      return;
    }

    fetch("./telemetry.json", { cache: "no-store" })
      .then(function (r) {
        return r.ok ? r.text() : "No telemetry.json loaded.";
      })
      .then(function (t) {
        drawer.textContent = t;
      })
      .catch(function () {
        drawer.textContent = "Telemetry fetch unavailable offline.";
      });
  }

  function mountHud() {
    if (document.getElementById("wolf-sky-hud")) return;

    const hud = document.createElement("div");
    hud.id = "wolf-sky-hud";
    hud.className = "wolf-sky-hud";
    hud.setAttribute("role", "region");
    hud.setAttribute("aria-label", "Sky Sentinel Controls");

    hud.innerHTML =
      '<p class="wolf-sky-summary">' +
      'Interior dome view: looking outward from ground level. Tap below for raw telemetry.' +
      '</p>' +
      '<div class="wolf-sky-actions">' +
      '<button type="button" class="wolf-sky-btn" id="wolf-reset-view">Center Horizon</button>' +
      '<button type="button" class="wolf-sky-btn" id="wolf-toggle-feed" aria-expanded="false">Raw Telemetry</button>' +
      '</div>' +
      '<pre class="wolf-sky-drawer" id="wolf-sky-feed"></pre>';

    document.body.appendChild(hud);

    const drawer = document.getElementById("wolf-sky-feed");
    const toggleBtn = document.getElementById("wolf-toggle-feed");
    const resetBtn = document.getElementById("wolf-reset-view");

    toggleBtn.addEventListener("click", function () {
      const open = drawer.classList.toggle("is-open");
      toggleBtn.setAttribute("aria-expanded", String(open));
      toggleBtn.textContent = open ? "Hide Telemetry" : "Raw Telemetry";
      if (open && !drawer.textContent.trim()) {
        loadTelemetry(drawer);
      }
    });

    resetBtn.addEventListener("click", function () {
      applyDomeInversion();
      if (window.camera && typeof window.camera.lookAt === "function") {
        window.camera.lookAt(0, 0.15, -1);
      }
      if (window.controls && typeof window.controls.update === "function") {
        window.controls.update();
      }
    });
  }

  function init() {
    applyDomeInversion();
    mountHud();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();

/* WOLF_SKY_AUTO_ZOOM */
window.__WOLF_SKY_CONFIG = Object.assign({autoZoom:true,gridRings:6,gridSpokes:12,cardClearancePx:132,notesNamespace:'afn_sky_'}, window.__WOLF_SKY_CONFIG || {});

// WOLF_SENTINEL_DEPTH_PATCH_V2
(() => {
  const mount = document.querySelector("#domeStage, .dome-stage, canvas")?.parentElement || document.body;
  if (!mount) return;
  mount.classList.add("wolf-dome-stage");
  if (!mount.querySelector(".wolf-dome-grid-overlay")) {
    const grid = document.createElement("div");
    grid.className = "wolf-dome-grid-overlay";
    mount.prepend(grid);
  }
  document.getElementById("wolfDepthHud")?.remove();
  const hud = document.createElement("div");
  hud.id = "wolfDepthHud";
  hud.className = "wolf-sentinel-hud-bar";
  hud.innerHTML = `
    <button type="button" data-mode="inside">Inside Dome</button>
    <button type="button" data-mode="outside-in">Outside-In</button>
    <button type="button" data-mode="compare">Compare</button>
    <button type="button" id="wolfZoomOut" aria-label="Zoom out">-</button>
    <span id="wolfDepthReadout" class="wolf-zoom-readout">Zoom 1.0x</span>
    <button type="button" id="wolfZoomIn" aria-label="Zoom in">+</button>
    <button type="button" id="wolfDepthReset">Reset</button>
  `;
  mount.parentElement?.insertBefore(hud, mount);

  const readout = hud.querySelector("#wolfDepthReadout");
  let zoom = 1.0;

  const syncReadout = (z, mode) => {
    zoom = Number(z) || 1.0;
    if (readout) {
      readout.textContent = `Zoom ${zoom.toFixed(1)}x`;
    }
    if (mode) {
      mount.dataset.viewMode = mode;
      hud.querySelectorAll("button[data-mode]").forEach((b) => b.classList.toggle("active", b.dataset.mode === mode));
    }
  };

  const applyDepthZoom = (z) => {
    const clamped = Math.max(0.65, Math.min(8.0, Number(z) || 1.0));
    if (window.__wolfDomeBridge?.setZoom) {
      const actual = window.__wolfDomeBridge.setZoom(clamped);
      syncReadout(actual);
    } else {
      syncReadout(clamped);
    }
  };

  const setMode = (mode) => {
    if (window.__wolfDomeBridge?.setViewMode) {
      const actual = window.__wolfDomeBridge.setViewMode(mode);
      const st = window.__wolfDomeBridge.getState();
      syncReadout(st.zoom, actual);
    } else {
      syncReadout(zoom, mode);
    }
  };

  window.addEventListener("wolf:dome-state", (e) => {
    if (e.detail) syncReadout(e.detail.zoom, e.detail.mode);
  });

  setMode("inside");
  applyDepthZoom(1.0);

  hud.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-mode]");
    if (btn) setMode(btn.dataset.mode);
  });
  hud.querySelector("#wolfZoomIn")?.addEventListener("click", () => applyDepthZoom(zoom * 1.35));
  hud.querySelector("#wolfZoomOut")?.addEventListener("click", () => applyDepthZoom(zoom / 1.35));
  hud.querySelector("#wolfDepthReset")?.addEventListener("click", () => {
    if (window.__wolfDomeBridge?.resetView) {
      const z = window.__wolfDomeBridge.resetView();
      syncReadout(z);
    } else {
      applyDepthZoom(1.0);
    }
  });
})();

// WOLF_SENTINEL_TARGET_CARD_V4
(() => {
  if (window.__wolfTargetCardBound) return;
  window.__wolfTargetCardBound = true;

  const calmCopy = (txt) => String(txt || "")
    .replace(/\b(CRITICAL|DOOM|EMERGENCY|LETHAL|IMMINENT)\b/gi, "ADVISORY")
    .replace(/alert/gi, "notice");

  const ensureCard = () => {
    let card = document.getElementById("wolfTargetInfoCard");
    if (card) return card;
    card = document.createElement("aside");
    card.id = "wolfTargetInfoCard";
    card.className = "wolf-target-info-card";
    card.hidden = true;
    card.innerHTML = `
      <div class="wolf-target-info-card__head">
        <strong id="wolfCardTitle">TARGET</strong>
        <button type="button" class="wolf-target-info-card__close" id="wolfCardClose">Close</button>
      </div>
      <div class="wolf-target-info-card__rows" id="wolfCardRows"></div>
    `;
    document.body.appendChild(card);
    card.querySelector("#wolfCardClose")?.addEventListener("click", () => { card.hidden = true; });
  // wolf_dbltap_collapse: dblclick or double-tap collapses inspector card
  card.addEventListener("dblclick", () => { card.hidden = true; });
  let _lastCardTap = 0;
  card.addEventListener("touchend", () => {
    const now = Date.now();
    if (now - _lastCardTap < 320) { card.hidden = true; _lastCardTap = 0; }
    else { _lastCardTap = now; }
  }, { passive: true });
    return card;
  };

  const renderCard = (meta) => {
    const card = ensureCard();
    const title = card.querySelector("#wolfCardTitle");
    const rows = card.querySelector("#wolfCardRows");
    if (title) title.textContent = calmCopy(meta.name || "Sky Target");
    const entries = [
      ["Sky Addr", meta.coords || "Pending"],
      ["Depth Tier", meta.depth || "Shell Lock"],
      ["Mag (inv.)", meta.mag || "Smaller = brighter"],
      ["Shift", meta.shift || "Unmeasured"],
      ["Source", calmCopy(meta.source || "Local / Sample")],
      ["Notes", calmCopy(meta.notes || "Routine sky-view record; no alarm.")]
    ];
    if (rows) {
      rows.innerHTML = entries.map(([k, v]) => `<span>${k}</span><span>${v}</span>`).join("");
    }
    card.hidden = false;
  };

  const extractMeta = (el) => {
    const ds = el.dataset || {};
    const label = ds.targetName || ds.name || el.getAttribute("aria-label") || el.textContent?.trim()?.slice(0, 32) || "Target";
    return {
      name: label,
      coords: ds.coords || ds.skyAddress || (ds.ra && ds.dec ? `${ds.ra}°, ${ds.dec}°` : "See viewport"),
      depth: ds.depthLayer ? `Layer ${ds.depthLayer}` : "3+1 Dome",
      mag: ds.mag || "Smaller = brighter",
      shift: ds.shift || "Check spectrum",
      source: ds.source || "Telemetry / Sample",
      notes: ds.notes || ""
    };
  };

  const fadeLinks = (z) => {
    document.querySelectorAll("line.star-link, path.star-link, [data-star-link]").forEach((ln) => {
      const tier = parseFloat(ln.dataset.depthLayer || "1");
      const fade = Math.max(0.12, Math.min(0.85, 0.7 / (1 + Math.abs(z - tier) * 0.45)));
      ln.style.opacity = fade.toFixed(2);
    });
  };

  window.wolfOnTargetSelect = (meta = {}) => {
    renderCard(meta);
    const zoomMatch = document.getElementById("wolfDepthReadout")?.textContent?.match(/([0-9.]+)x/);
    fadeLinks(zoomMatch ? parseFloat(zoomMatch[1]) : 1.0);
  };

  document.addEventListener("click", (e) => {
    const target = e.target.closest("[data-target-id], [data-target-name], .sky-target, .target-marker, .reticle-hit");
    if (!target) return;
    window.wolfOnTargetSelect(extractMeta(target));
  }, true);
})();

// WOLF_3D_ZOOM_GALAXY_START
(() => {
  if (window.__wolf3dZoomGalaxyReady) return;
  window.__wolf3dZoomGalaxyReady = true;

  function tuneControls() {
    const ctrl = window.controls || window.orbitControls || window.__wolfControls;
    const cam = window.camera || window.__wolfCamera;
    if (ctrl) {
      ctrl.enableZoom = true;
      ctrl.zoomSpeed = 1.25;
      ctrl.minDistance = 0.05;
      ctrl.maxDistance = 420;
      ctrl.rotateSpeed = -0.45;
      ctrl.enableDamping = true;
      ctrl.dampingFactor = 0.08;
      ctrl.update();
    }
    if (cam) {
      cam.near = 0.01;
      cam.far = 1200;
      if (typeof cam.fov === "number" && cam.fov < 74) {
        cam.fov = 76;
      }
      cam.updateProjectionMatrix();
    }
  }

  function ensureDeepSkyDrawer() {
    if (document.getElementById("wolf-deepsky-drawer")) return;
    const details = document.createElement("details");
    details.id = "wolf-deepsky-drawer";
    details.style.cssText = [
      "position:fixed",
      "right:12px",
      "bottom:64px",
      "z-index:36",
      "max-width:min(360px,calc(100vw - 24px))",
      "background:rgba(15,23,32,0.92)",
      "border:1px solid rgba(120,154,180,0.35)",
      "border-radius:8px",
      "color:#d8e1ea",
      "font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace",
      "font-size:12px"
    ].join(";");

    const summary = document.createElement("summary");
    summary.textContent = "Deep-Sky & Galaxies";
    summary.style.cssText = "padding:10px 12px;cursor:pointer;list-style:none;";

    const body = document.createElement("div");
    body.style.cssText = "padding:0 12px 12px;display:flex;flex-direction:column;gap:8px;";
    body.innerHTML = '<div style="color:#9fb3c8;">Loading discoveries & captures...</div>';

    details.append(summary, body);
    document.body.appendChild(details);

    Promise.allSettled([
      fetch("./discoveries.json", { cache: "no-store" }).then((r) => r.ok ? r.json() : null),
      fetch("./sky_captures_manifest.json", { cache: "no-store" }).then((r) => r.ok ? r.json() : null),
      fetch("./captures/swpc_live_summary.json", { cache: "no-store" }).then((r) => r.ok ? r.json() : null)
    ]).then(([discRes, capRes, swpcRes]) => {
      const disc = discRes.status === "fulfilled" ? discRes.value : null;
      const caps = capRes.status === "fulfilled" ? capRes.value : null;
      const swpc = swpcRes.status === "fulfilled" ? swpcRes.value : null;
      const items = Array.isArray(disc?.items) ? disc.items : (Array.isArray(disc) ? disc : []);
      const capCount = Array.isArray(caps?.captures) ? caps.captures.length : 0;
      const lines = [];
      lines.push(`<div>Captures indexed: <strong>${capCount}</strong></div>`);
      if (swpc) {
        const kp = swpc.kp_latest?.Kp;
        const mag = swpc.solar_wind_mag_latest || {};
        const pl = swpc.solar_wind_plasma_latest || {};
        const xr = swpc.xray_flux_latest || {};
        const ap = swpc.apod_latest || {};
        const fmtXray = (f) => {
          if (typeof f !== "number" || f <= 0) return "--";
          if (f < 1e-7) return `A${(f / 1e-8).toFixed(1)}`;
          if (f < 1e-6) return `B${(f / 1e-7).toFixed(1)}`;
          if (f < 1e-5) return `C${(f / 1e-6).toFixed(1)}`;
          if (f < 1e-4) return `M${(f / 1e-5).toFixed(1)}`;
          return `X${(f / 1e-4).toFixed(1)}`;
        };
        const safeText = (v) => String(v ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
        const gScale = (k) => {
          if (typeof k !== "number") return { label: "--", color: "#9fb3c8" };
          if (k >= 9) return { label: "G5 Extreme", color: "#f87171" };
          if (k >= 8) return { label: "G4 Severe", color: "#f87171" };
          if (k >= 7) return { label: "G3 Strong", color: "#fb923c" };
          if (k >= 6) return { label: "G2 Moderate", color: "#fbbf24" };
          if (k >= 5) return { label: "G1 Minor", color: "#fbbf24" };
          if (k >= 4) return { label: "Active", color: "#fde047" };
          return { label: "G0 Quiet", color: "#6ee7b7" };
        };
        const gs = gScale(kp);
        const windSrc = safeText(pl.source || mag.source || "RTSW");
        const speedStr = typeof pl.proton_speed === "number" ? `${pl.proton_speed.toFixed(0)} km/s` : "--";
        const densStr = typeof pl.proton_density === "number" ? `${pl.proton_density.toFixed(1)} p/cc` : "--";
        const btStr = typeof mag.bt === "number" ? `${mag.bt.toFixed(1)} nT` : "--";
        const bzStr = typeof mag.bz_gsm === "number" ? `${mag.bz_gsm.toFixed(1)} nT` : "--";
        const kpStr = typeof kp === "number" ? kp.toFixed(2) : "--";
        const xrayStr = fmtXray(xr.flux);
        const updatedUtc = typeof swpc.generated_utc === "string" ? safeText(swpc.generated_utc.slice(11, 16) + "Z") : "--";
        const apodHref = ap.permalink || ap.url || "";
        const apodHtml = apodHref && ap.title
          ? `<div>APOD: <a href="${safeText(apodHref)}" target="_blank" rel="noopener noreferrer" style="color:#7fb3d5;">${safeText(ap.title)}</a></div>`
          : "";
        lines.push(
          `<div style="border-top:1px solid rgba(120,154,180,0.25);padding-top:6px;display:flex;flex-direction:column;gap:2px;">` +
          `<div style="display:flex;justify-content:space-between;align-items:center;"><strong>Space Weather (${windSrc})</strong><span style="color:#9fb3c8;font-size:11px;">${updatedUtc}</span></div>` +
          `<div>Kp: <strong>${kpStr}</strong> <span style="color:${gs.color};">(${gs.label})</span> | X-Ray: <strong>${xrayStr}</strong></div>` +
          `<div>Wind: <strong>${speedStr}</strong> (${densStr})</div>` +
          `<div>IMF Bt: <strong>${btStr}</strong> | Bz: <strong>${bzStr}</strong></div>` +
          apodHtml +
          `</div>`
        );
      }
      if (Array.isArray(caps?.captures) && caps.captures.length > 0) {
        const safeText = (v) => String(v ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
        const thumbs = caps.captures.slice(0, 4).map((c) => {
          const href = safeText("./" + String(c.path || "").replace(/^\.?\//, ""));
          const label = safeText(String(c.filename || "capture").replace(/\.(jpg|jpeg|png|webp)$/i, "").replace(/^noaa_/, "").replace(/_/g, " ").toUpperCase());
          return (
            `<a href="${href}" target="_blank" rel="noopener noreferrer" style="display:flex;flex-direction:column;gap:2px;text-decoration:none;color:#7fb3d5;width:calc(50% - 4px);">` +
            `<img src="${href}" alt="${label}" loading="lazy" style="width:100%;height:74px;object-fit:cover;border-radius:4px;border:1px solid rgba(120,154,180,0.3);background:#091018;" />` +
            `<span style="font-size:10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${label}</span>` +
            `</a>`
          );
        }).join("");
        lines.push(
          `<div style="border-top:1px solid rgba(120,154,180,0.25);padding-top:6px;">` +
          `<div style="margin-bottom:4px;"><strong>Solar Reference Captures</strong></div>` +
          `<div style="display:flex;flex-wrap:wrap;gap:6px;">${thumbs}</div>` +
          `</div>`
        );
      }
      if (items.length === 0) {
        lines.push('<div style="color:#9fb3c8;">No extra galaxy entries in discoveries.json yet.</div>');
      } else {
        for (const row of items.slice(0, 8)) {
          const name = row.name || row.id || "Target";
          const ra = Number(row.ra_deg ?? row.ra ?? 0);
          const dec = Number(row.dec_deg ?? row.dec ?? 0);
          const url = `https://aladin.cds.unistra.fr/AladinLite/?target=${encodeURIComponent(ra.toFixed(5) + " " + dec.toFixed(5))}&fov=0.35`;
          lines.push(
            `<div style="border-top:1px solid rgba(120,154,180,0.2);padding-top:6px;">` +
            `<div><strong>${name}</strong> (RA ${ra.toFixed(2)}, Dec ${dec.toFixed(2)})</div>` +
            `<a href="${url}" target="_blank" rel="noopener noreferrer" style="color:#7fb3d5;">Open AladinLite</a>` +
            `</div>`
          );
        }
      }
      body.innerHTML = lines.join("");
    });
  }

  window.addEventListener("DOMContentLoaded", () => {
    tuneControls();
    ensureDeepSkyDrawer();
    setTimeout(tuneControls, 600);
  });
  window.addEventListener("resize", tuneControls);
})();
// WOLF_3D_ZOOM_GALAXY_END

// WOLF_HUD_CLUSTER_START
(() => {
  if (window.__wolfHudClusterReady) return;
  window.__wolfHudClusterReady = true;

  function collapseSecondaryPanels() {
    document.querySelectorAll("details").forEach((el) => {
      if (el.id !== "wolf-deepsky-drawer") {
        el.open = false;
      }
    });
    const guide = document.querySelector(".guide-drawer");
    if (guide && !guide.dataset.userToggled) {
      guide.classList.remove("open", "active");
    }
  }

  function ensureBottomMenuDrawer() {
    if (document.getElementById("wolf-hud-menu-drawer")) return;
    const details = document.createElement("details");
    details.id = "wolf-hud-menu-drawer";
    details.style.cssText = [
      "position:fixed",
      "left:12px",
      "bottom:64px",
      "z-index:35",
      "max-width:min(320px,calc(100vw - 24px))",
      "background:rgba(15,23,32,0.92)",
      "border:1px solid rgba(120,154,180,0.32)",
      "border-radius:8px",
      "color:#d8e1ea",
      "font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace",
      "font-size:12px"
    ].join(";");

    const summary = document.createElement("summary");
    summary.textContent = "Controls & Sheets Queue";
    summary.style.cssText = "padding:10px 12px;cursor:pointer;list-style:none;";

    const panel = document.createElement("div");
    panel.className = "wolf-drawer-panel";

    const rehomeSelectors = [".wolf-layers-bar", ".wolf-floating-pills"];
    let moved = 0;
    for (const sel of rehomeSelectors) {
      document.querySelectorAll(sel).forEach((node) => {
        if (!panel.contains(node)) {
          node.style.position = "static";
          node.style.inset = "auto";
          node.style.maxWidth = "100%";
          panel.appendChild(node);
          moved += 1;
        }
      });
    }

    const status = document.createElement("div");
    status.style.color = "#9fb3c8";
    status.textContent = moved > 0
      ? `Grouped ${moved} control strip(s) into drawer.`
      : "Using native control strips.";
    panel.appendChild(status);

    details.append(summary, panel);
    document.body.appendChild(details);
  }

  window.addEventListener("DOMContentLoaded", () => {
    collapseSecondaryPanels();
    ensureBottomMenuDrawer();
  });
})();
// WOLF_HUD_CLUSTER_END

// WOLF_ATLAS_EXPANSION_START
(() => {
  if (window.__wolfAtlasUIReady) return;
  window.__wolfAtlasUIReady = true;

  const esc = (v) => String(v ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const mountAtlasBar = () => {
    if (document.getElementById("wolfAtlasBar")) return;
    const hud = document.querySelector(".wolf-sentinel-hud-bar");
    const bar = document.createElement("div");
    bar.id = "wolfAtlasBar";
    bar.className = "wolf-atlas-bar";
    bar.innerHTML = `
      <button type="button" data-cat="all" class="active">All</button>
      <button type="button" data-cat="nebula">Nebulae</button>
      <button type="button" data-cat="galaxy">Galaxies</button>
      <button type="button" data-cat="cluster">Clusters</button>
      <button type="button" data-cat="extreme">Extreme</button>
      <button type="button" data-cat="star">Stars</button>
      <span class="wolf-atlas-sep" aria-hidden="true"></span>
      <button type="button" data-layer="constellations" class="active">Lines</button>
      <button type="button" data-layer="milkyway" class="active">Milky Way</button>
      <button type="button" data-layer="overhead">Overhead</button>
      <span id="wolfAtlasStatus" class="wolf-atlas-status">Atlas loading...</span>
    `;
    if (hud && hud.parentElement) {
      hud.parentElement.insertBefore(bar, hud.nextSibling);
    } else {
      document.body.appendChild(bar);
    }

    bar.addEventListener("click", (e) => {
      const catBtn = e.target.closest("button[data-cat]");
      if (catBtn && window.__wolfDomeBridge?.setCategory) {
        window.__wolfDomeBridge.setCategory(catBtn.dataset.cat);
        return;
      }
      const layBtn = e.target.closest("button[data-layer]");
      if (layBtn && window.__wolfDomeBridge?.toggleLayer) {
        window.__wolfDomeBridge.toggleLayer(layBtn.dataset.layer);
      }
    });

    window.addEventListener("wolf:atlas-ready", (e) => {
      const d = e.detail || {};
      const c = d.counts || {};
      const labels = {
        all: `All (${c.total || 134})`,
        nebula: `Nebulae (${c.nebula || 33})`,
        galaxy: `Galaxies (${c.galaxy || 32})`,
        cluster: `Clusters (${c.cluster || 21})`,
        extreme: `Extreme (${c.extreme || 17})`,
        star: `Stars (${c.star || 31})`,
      };
      bar.querySelectorAll("button[data-cat]").forEach((b) => {
        b.textContent = labels[b.dataset.cat] || b.textContent;
        b.classList.toggle("active", b.dataset.cat === d.category);
      });
      bar.querySelector('button[data-layer="constellations"]')?.classList.toggle("active", !!d.showConstellations);
      bar.querySelector('button[data-layer="milkyway"]')?.classList.toggle("active", !!d.showMilkyWay);
      bar.querySelector('button[data-layer="overhead"]')?.classList.toggle("active", !!d.overheadOnly);
      const st = bar.querySelector("#wolfAtlasStatus");
      if (st) st.textContent = `${d.visibleCount ?? 0} shown · ${d.aboveCount ?? 0} overhead`;
    });
  };

  // Multi-wavelength CDS HiPS2FITS cutout renderer on target selection
  const SURVEYS = [
    { id: "CDS/P/DSS2/color", label: "Optical DSS2" },
    { id: "CDS/P/2MASS/color", label: "Near-IR 2MASS" },
    { id: "CDS/P/allWISE/color", label: "Mid-IR WISE" },
    { id: "CDS/P/Finkbeiner", label: "H-Alpha" },
  ];

  const defaultFovFor = (d) => {
    const code = String(d?.code || "").toUpperCase();
    if (["M31", "LMC", "SMC", "NGC7000", "NGC3372"].includes(code)) return 2.2;
    if (["NGC6960", "NGC6992", "NGC2237", "IC1805", "NGC1499", "M45"].includes(code)) return 1.4;
    if (["M57", "NGC6543", "NGC2392", "M27", "NGC7293"].includes(code)) return 0.25;
    if (d?.cat === "nebula") return 0.9;
    if (d?.cat === "galaxy") return 0.45;
    if (d?.cat === "cluster") return 0.7;
    return 0.32;
  };

  const hipsUrl = (ra, dec, fov, survey) =>
    "https://alasky.cds.unistra.fr/hips-image-services/hips2fits" +
    `?hips=${encodeURIComponent(survey)}&width=360&height=210&fov=${fov}` +
    `&projection=TAN&coordsys=icrs&ra=${Number(ra).toFixed(5)}&dec=${Number(dec).toFixed(5)}&format=jpg`;

  window.addEventListener("wolf:target-selected", (e) => {
    const d = e.detail;
    const host = document.getElementById("target-details");
    if (!d || !host || !Number.isFinite(d.ra) || !Number.isFinite(d.dec)) return;

    host.querySelector(".wolf-cutout-box")?.remove();
    const fov = defaultFovFor(d);
    const hasAlt = Number.isFinite(d.alt_deg);
    const altBadge = hasAlt
      ? `<span class="wolf-horizon-pill ${d.above_horizon ? "is-up" : "is-down"}">${d.above_horizon ? "OVERHEAD" : "BELOW HORIZON"} · Alt ${d.alt_deg.toFixed(1)}° Az ${d.az_deg.toFixed(0)}°</span>`
      : "";

    const box = document.createElement("div");
    box.className = "wolf-cutout-box";
    box.innerHTML = `
      <div class="wolf-cutout-head">
        <strong>Telescope Cutout (RA ${Number(d.ra).toFixed(3)}°, Dec ${Number(d.dec).toFixed(3)}°)</strong>
        ${altBadge}
      </div>
      <div class="wolf-band-row">
        ${SURVEYS.map((s, i) => `<button type="button" data-survey="${esc(s.id)}" class="${i === 0 ? "active" : ""}">${esc(s.label)}</button>`).join("")}
      </div>
      <div class="wolf-cutout-frame">
        <img class="wolf-cutout-img" alt="${esc(d.target_id || d.id || "Sky cutout")}" loading="lazy" />
        <div class="wolf-cutout-note">Loading live sky survey cutout...</div>
      </div>
      <div class="wolf-cutout-links">
        <a href="https://aladin.cds.unistra.fr/AladinLite/?target=${encodeURIComponent(Number(d.ra).toFixed(5) + " " + Number(d.dec).toFixed(5))}&fov=${fov}" target="_blank" rel="noopener noreferrer">Open Aladin Lite</a>
        <a href="https://skyview.gsfc.nasa.gov/current/cgi/runquery.pl?Position=${encodeURIComponent(Number(d.ra).toFixed(5) + "," + Number(d.dec).toFixed(5))}&Survey=DSS2+Red&Pixels=400&Size=${fov}" target="_blank" rel="noopener noreferrer">NASA SkyView</a>
      </div>
    `;
    host.prepend(box);

    const img = box.querySelector(".wolf-cutout-img");
    const note = box.querySelector(".wolf-cutout-note");
    const loadSurvey = (surveyId) => {
      note.textContent = `Fetching ${surveyId.split("/")[2] || "survey"} cutout...`;
      note.hidden = false;
      img.style.opacity = "0.25";
      img.onload = () => {
        note.hidden = true;
        img.style.opacity = "1";
      };
      img.onerror = () => {
        note.textContent = "Live survey cutout unavailable offline — tap Aladin Lite or SkyView when online.";
        note.hidden = false;
        img.style.opacity = "0.1";
      };
      img.src = hipsUrl(d.ra, d.dec, fov, surveyId);
    };

    box.querySelector(".wolf-band-row")?.addEventListener("click", (ev) => {
      const btn = ev.target.closest("button[data-survey]");
      if (!btn) return;
      box.querySelectorAll(".wolf-band-row button").forEach((b) => b.classList.toggle("active", b === btn));
      loadSurvey(btn.dataset.survey);
    });
    loadSurvey(SURVEYS[0].id);
  });

  // Add Featured Nebulae & Deep-Sky Slew Jump buttons into the Deep-Sky drawer
  const injectJumpShowcase = () => {
    const drawer = document.getElementById("wolf-deepsky-drawer");
    if (!drawer || drawer.querySelector(".wolf-jump-section")) return;
    const body = drawer.querySelector("div");
    if (!body) return;
    const featured = [
      ["M42", "Orion Nebula"],
      ["IC434", "Horsehead"],
      ["NGC7293", "Helix"],
      ["NGC6960", "Veil SNR"],
      ["M16", "Eagle / Pillars"],
      ["M1", "Crab SNR"],
      ["M31", "Andromeda"],
      ["M51", "Whirlpool"],
      ["M87", "Virgo A BH"],
      ["SGR-A*", "Sgr A* Core"],
      ["NGC2237", "Rosette"],
      ["M45", "Pleiades"],
    ];
    const sec = document.createElement("div");
    sec.className = "wolf-jump-section";
    sec.innerHTML =
      `<div><strong>Slew to Featured Deep-Sky</strong></div>` +
      `<div class="wolf-jump-grid">` +
      featured.map(([code, label]) => `<button type="button" data-jump="${esc(code)}">${esc(label)}</button>`).join("") +
      `</div>`;
    sec.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-jump]");
      if (!btn) return;
      window.__wolfDomeBridge?.focusObject?.(btn.dataset.jump);
    });
    body.prepend(sec);
  };

  const initAtlasUI = () => {
    mountAtlasBar();
    setTimeout(injectJumpShowcase, 450);
  };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAtlasUI, { once: true });
  } else {
    initAtlasUI();
  }
})();
// WOLF_ATLAS_EXPANSION_END
