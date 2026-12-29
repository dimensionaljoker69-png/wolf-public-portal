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
    <button type="button" data-mode="outside-in">Outside-In (Proj.)</button>
    <button type="button" data-mode="compare">Compare (Proj.)</button>
    <span id="wolfDepthReadout" class="wolf-zoom-readout">Pinch 1.0x</span>
    <button type="button" id="wolfDepthReset">Reset</button>
  `;
  mount.parentElement?.insertBefore(hud, mount);

  const readout = hud.querySelector("#wolfDepthReadout");
  let zoom = 1.0;

  const applyDepthZoom = (z) => {
    zoom = Math.max(0.5, Math.min(3.0, z));
    if (readout) readout.textContent = `Pinch ${zoom.toFixed(1)}x`;
    document.querySelectorAll(".depth-shell, [data-depth-layer]").forEach((el, i) => {
      const tier = parseFloat(el.dataset.depthLayer || (i + 1));
      const push = (zoom - 1.0) * tier * 42;
      const scale = Math.max(0.35, 1.0 + (zoom - 1.0) * (0.28 / tier));
      const alpha = Math.max(0.22, Math.min(1.0, 1.0 - Math.abs(zoom - 1.0) * 0.14 * (tier - 1)));
      el.style.transform = `translateZ(${push.toFixed(1)}px) scale(${scale.toFixed(2)})`;
      el.style.opacity = alpha.toFixed(2);
    });
  };

  const setMode = (mode) => {
    mount.dataset.viewMode = mode;
    hud.querySelectorAll("button[data-mode]").forEach(b => b.classList.toggle("active", b.dataset.mode === mode));
  };
  setMode("inside");
  applyDepthZoom(1.0);

  hud.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-mode]");
    if (btn) setMode(btn.dataset.mode);
  });
  hud.querySelector("#wolfDepthReset")?.addEventListener("click", () => applyDepthZoom(1.0));

  const pointers = new Map();
  let pinchStartDist = 0;
  let pinchStartZoom = 1.0;
  const dist = () => {
    const pts = [...pointers.values()];
    return Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
  };

  mount.addEventListener("pointerdown", (e) => {
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 2) {
      pinchStartDist = Math.max(1, dist());
      pinchStartZoom = zoom;
    }
  });
  mount.addEventListener("pointermove", (e) => {
    if (!pointers.has(e.pointerId)) return;
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 2 && pinchStartDist > 0) {
      applyDepthZoom(pinchStartZoom * (dist() / pinchStartDist));
    }
  });
  const endPointer = (e) => {
    pointers.delete(e.pointerId);
    if (pointers.size < 2) pinchStartDist = 0;
  };
  mount.addEventListener("pointerup", endPointer);
  mount.addEventListener("pointercancel", endPointer);

  mount.addEventListener("wheel", (e) => {
    e.preventDefault();
    applyDepthZoom(zoom + (e.deltaY < 0 ? 0.12 : -0.12));
  }, { passive: false });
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
