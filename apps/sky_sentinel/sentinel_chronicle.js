(() => {
  const POLL_INTERVAL_MS = 300000;
  const LIVE_THRESHOLD_MIN = 10;
  const DEFAULT_WINDOW_MIN = 45;

  const state = {
    modeOverride: null,
    telemetryMeta: {
      updatedAt: null,
      windowMinutes: DEFAULT_WINDOW_MIN,
      streamMode: "live"
    },
    discoveries: []
  };

  function parseTimestamp(data) {
    if (!data || typeof data !== "object") return null;
    const candidate = data.updated_at || data.generated_at || data.timestamp || data.time;
    if (!candidate) return null;
    const parsed = Date.parse(candidate);
    return Number.isNaN(parsed) ? null : parsed;
  }

  function formatAge(ageMinutes) {
    if (ageMinutes < 1) return "T-0m";
    if (ageMinutes < 60) return `T-${Math.floor(ageMinutes)}m`;
    const hrs = Math.floor(ageMinutes / 60);
    const mins = Math.floor(ageMinutes % 60);
    return `T-${hrs}h ${mins}m`;
  }

  function resolveTimeframeStatus() {
    const now = Date.now();
    const updatedMs = state.telemetryMeta.updatedAt || now;
    const ageMin = Math.max(0, (now - updatedMs) / 60000);
    const winMin = state.telemetryMeta.windowMinutes || DEFAULT_WINDOW_MIN;
    const effectiveMode = state.modeOverride
      || (ageMin <= LIVE_THRESHOLD_MIN && state.telemetryMeta.streamMode !== "recorded" ? "live" : "recorded");

    return {
      mode: effectiveMode,
      ageLabel: formatAge(ageMin),
      windowMinutes: winMin
    };
  }

  function injectStyles() {
    if (document.getElementById("wolf-sentinel-chronicle-style")) return;
    const style = document.createElement("style");
    style.id = "wolf-sentinel-chronicle-style";
    style.textContent = `
      #wolf-chronicle-bar {
        position: fixed;
        top: 12px;
        left: 12px;
        z-index: 9999;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px;
        padding: 8px 12px;
        border-radius: 10px;
        background: rgba(8, 13, 24, 0.88);
        border: 1px solid rgba(94, 234, 212, 0.35);
        color: #e2e8f0;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 12px;
        backdrop-filter: blur(8px);
        max-width: calc(100vw - 24px);
      }
      .wolf-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 3px 8px;
        border-radius: 999px;
        font-weight: 700;
        letter-spacing: 0.04em;
      }
      .wolf-badge-live {
        background: rgba(16, 185, 129, 0.2);
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.5);
      }
      .wolf-badge-recorded {
        background: rgba(245, 158, 11, 0.2);
        color: #fbbf24;
        border: 1px solid rgba(251, 191, 36, 0.5);
      }
      .wolf-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: currentColor;
      }
      .wolf-btn {
        background: rgba(30, 41, 59, 0.9);
        color: #cbd5e1;
        border: 1px solid rgba(148, 163, 184, 0.35);
        border-radius: 6px;
        padding: 4px 8px;
        font-family: inherit;
        font-size: 11px;
        cursor: pointer;
      }
      .wolf-btn:hover {
        border-color: #38bdf8;
        color: #ffffff;
      }
      #wolf-discovery-drawer {
        position: fixed;
        top: 58px;
        left: 12px;
        z-index: 9999;
        width: min(380px, calc(100vw - 24px));
        max-height: 72vh;
        overflow-y: auto;
        padding: 12px;
        border-radius: 10px;
        background: rgba(8, 13, 24, 0.94);
        border: 1px solid rgba(56, 189, 248, 0.4);
        color: #e2e8f0;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 12px;
        display: none;
      }
      #wolf-discovery-drawer.open {
        display: block;
      }
      .wolf-disc-card {
        padding: 8px;
        margin-top: 8px;
        border-radius: 8px;
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.25);
      }
      .wolf-disc-form {
        display: grid;
        gap: 6px;
        margin-top: 10px;
        padding-top: 10px;
        border-top: 1px solid rgba(148, 163, 184, 0.25);
      }
      .wolf-disc-form label {
        display: flex;
        flex-direction: column;
        gap: 2px;
        font-size: 11px;
        color: #94a3b8;
      }
      .wolf-disc-form input, .wolf-disc-form select {
        background: #0f172a;
        color: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.4);
        border-radius: 5px;
        padding: 5px 7px;
        font-family: inherit;
        font-size: 12px;
      }
    `;
    document.head.appendChild(style);
  }

  function renderUI() {
    injectStyles();
    let bar = document.getElementById("wolf-chronicle-bar");
    if (!bar) {
      bar = document.createElement("div");
      bar.id = "wolf-chronicle-bar";
      document.body.appendChild(bar);
    }

    let drawer = document.getElementById("wolf-discovery-drawer");
    if (!drawer) {
      drawer = document.createElement("div");
      drawer.id = "wolf-discovery-drawer";
      document.body.appendChild(drawer);
    }

    const tf = resolveTimeframeStatus();
    const isLive = tf.mode === "live";
    const badgeClass = isLive ? "wolf-badge wolf-badge-live" : "wolf-badge wolf-badge-recorded";
    const badgeText = isLive
      ? `LIVE TELEMETRY (${tf.ageLabel})`
      : `RECORDED PLAYBACK • ${tf.windowMinutes}-MIN WATCH (${tf.ageLabel})`;

    bar.innerHTML = `
      <span class="${badgeClass}"><span class="wolf-dot"></span>${badgeText}</span>
      <button type="button" class="wolf-btn" id="wolf-toggle-tf">
        ${isLive ? `Switch to ${tf.windowMinutes}m Replay` : "Switch to Live"}
      </button>
      <button type="button" class="wolf-btn" id="wolf-toggle-disc">
        Discoveries (${state.discoveries.length})
      </button>
    `;

    document.getElementById("wolf-toggle-tf").onclick = () => {
      state.modeOverride = isLive ? "recorded" : "live";
      renderUI();
    };

    document.getElementById("wolf-toggle-disc").onclick = () => {
      drawer.classList.toggle("open");
    };

    const cardsHtml = state.discoveries.map((d) => `
      <div class="wolf-disc-card">
        <div><strong>${d.title}</strong> [${d.category || "SKY"}]</div>
        <div>Discovered by: <strong>${d.finder}</strong></div>
        <div style="color:#94a3b8;font-size:11px;">Instrument: ${d.instrument || "W.O.L.F. Sky Sentinel"} • AZ ${d.azimuth_deg ?? 0}° • EL ${d.elevation_deg ?? 0}° • ${d.observed_utc || ""}</div>
        <div style="color:#cbd5e1;margin-top:3px;">${d.notes || ""}</div>
      </div>
    `).join("");

    drawer.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong>W.O.L.F. DISCOVERY LEDGER</strong>
        <button type="button" class="wolf-btn" id="wolf-close-disc">Close</button>
      </div>
      ${cardsHtml}
      <form class="wolf-disc-form" id="wolf-disc-form">
        <strong>Log Discovery (100% Finder Credit)</strong>
        <label>Object / Event Title
          <input type="text" name="title" required value="" />
        </label>
        <label>Finder Name or Callsign
          <input type="text" name="finder" required value="" />
        </label>
        <label>Classification
          <select name="category">
            <option value="ORBITAL">ORBITAL</option>
            <option value="ATMOSPHERIC">ATMOSPHERIC</option>
            <option value="TRANSIENT">TRANSIENT</option>
            <option value="DEEP-SKY">DEEP-SKY</option>
          </select>
        </label>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">
          <label>Azimuth (deg)
            <input type="number" step="0.1" name="azimuth" value="180" />
          </label>
          <label>Elevation (deg)
            <input type="number" step="0.1" name="elevation" value="45" />
          </label>
        </div>
        <label>Observation Notes
          <input type="text" name="notes" value="" />
        </label>
        <button type="submit" class="wolf-btn">Stage & Copy Credit JSON</button>
        <div id="wolf-disc-feedback" style="color:#34d399;font-size:11px;"></div>
      </form>
    `;

    document.getElementById("wolf-close-disc").onclick = () => {
      drawer.classList.remove("open");
    };

    document.getElementById("wolf-disc-form").onsubmit = async (ev) => {
      ev.preventDefault();
      const fd = new FormData(ev.target);
      const entry = {
        id: `DISC-${new Date().getUTCFullYear()}-${String(state.discoveries.length + 1).padStart(4, "0")}`,
        title: String(fd.get("title") || "").trim(),
        finder: String(fd.get("finder") || "").trim(),
        instrument: "W.O.L.F. Sky Sentinel",
        category: String(fd.get("category") || "SKY"),
        azimuth_deg: Number(fd.get("azimuth") || 0),
        elevation_deg: Number(fd.get("elevation") || 0),
        observed_utc: new Date().toISOString().replace(/\.\d{3}Z$/, "Z"),
        notes: String(fd.get("notes") || "").trim()
      };
      state.discoveries.unshift(entry);
      renderUI();
      const updatedDrawer = document.getElementById("wolf-discovery-drawer");
      updatedDrawer.classList.add("open");
      const fb = document.getElementById("wolf-disc-feedback");
      const serialized = JSON.stringify(entry, null, 2);
      try {
        await navigator.clipboard.writeText(serialized);
        fb.textContent = `Staged ${entry.id} for ${entry.finder} and copied JSON to clipboard.`;
      } catch (_) {
        fb.textContent = `Staged ${entry.id} for ${entry.finder} in session ledger.`;
      }
    };
  }

  async function refreshTelemetryAndDiscoveries() {
    try {
      const tRes = await fetch("./telemetry.json", { cache: "no-store" });
      if (tRes.ok) {
        const tData = await tRes.json();
        state.telemetryMeta.updatedAt = parseTimestamp(tData) || Date.now();
        if (tData && typeof tData === "object") {
          if (typeof tData.window_minutes === "number") {
            state.telemetryMeta.windowMinutes = tData.window_minutes;
          }
          if (typeof tData.stream_mode === "string") {
            state.telemetryMeta.streamMode = tData.stream_mode;
          }
        }
      }
    } catch (_) {}

    try {
      const dRes = await fetch("./discoveries.json", { cache: "no-store" });
      if (dRes.ok) {
        const dData = await dRes.json();
        if (dData && Array.isArray(dData.entries)) {
          state.discoveries = dData.entries;
        }
      }
    } catch (_) {}

    renderUI();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", refreshTelemetryAndDiscoveries);
  } else {
    refreshTelemetryAndDiscoveries();
  }

  setInterval(refreshTelemetryAndDiscoveries, POLL_INTERVAL_MS);
})();

/* WOLF_SKY_AUTO_ZOOM */
window.__WOLF_SKY_CONFIG = Object.assign({autoZoom:true,gridRings:6,gridSpokes:12,cardClearancePx:132,notesNamespace:'afn_sky_'}, window.__WOLF_SKY_CONFIG || {});
