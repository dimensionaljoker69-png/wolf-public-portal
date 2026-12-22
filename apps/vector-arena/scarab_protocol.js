(() => {
  "use strict";

  const STORAGE_KEY = "wolf_scarab_protocol_v1";
  const STATE = {
    core: 0,
    sanitized: 0,
    parasitesBlocked: 0,
    starHeadingDeg: 0,
    starLocked: false,
    gamepadConnected: false,
    lastEvent: "READY"
  };

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function persist() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        core: STATE.core,
        sanitized: STATE.sanitized,
        parasitesBlocked: STATE.parasitesBlocked,
        starHeadingDeg: STATE.starHeadingDeg
      }));
    } catch (_) {}
  }

  function restore() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const d = JSON.parse(raw);
      if (typeof d.core === "number") STATE.core = clamp(d.core, 0, 100);
      if (typeof d.sanitized === "number") STATE.sanitized = Math.max(0, d.sanitized | 0);
      if (typeof d.parasitesBlocked === "number") STATE.parasitesBlocked = Math.max(0, d.parasitesBlocked | 0);
      if (typeof d.starHeadingDeg === "number") STATE.starHeadingDeg = ((d.starHeadingDeg % 360) + 360) % 360;
    } catch (_) {}
  }

  function ensureHudBadge() {
    const topbar = document.getElementById("topbar") || document.body;
    let badge = document.getElementById("wolf-scarab-hud");
    if (!badge) {
      badge = document.createElement("div");
      badge.id = "wolf-scarab-hud";
      badge.style.cssText = [
        "display:inline-flex",
        "align-items:center",
        "gap:8px",
        "padding:6px 10px",
        "min-height:44px",
        "font-size:0.95rem",
        "font-family:monospace",
        "color:#d4af37",
        "background:rgba(1,50,32,0.72)",
        "border:1px solid rgba(212,175,55,0.45)",
        "border-radius:6px",
        "margin-left:auto"
      ].join(";");
      topbar.appendChild(badge);
    }
    const lockGlyph = STATE.starLocked ? "STAR:LOCK" : "STAR:FREE";
    const gpGlyph = STATE.gamepadConnected ? "PAD:ON" : "PAD:--";
    badge.textContent = `CORE:${STATE.core}% | SAN:${STATE.sanitized} | ${lockGlyph} | ${gpGlyph}`;
  }

  function compactEntropy(amount = 15) {
    STATE.core = clamp(STATE.core + Math.abs(amount), 0, 100);
    STATE.lastEvent = `COMPACTED+${amount}`;
    persist();
    ensureHudBadge();
    return STATE.core;
  }

  function sanitizeDrop(payload) {
    const tag = payload && typeof payload === "object" ? String(payload.type || "shard") : String(payload || "shard");
    if (/parasite|worm|inject|exec/i.test(tag)) {
      STATE.parasitesBlocked += 1;
      STATE.lastEvent = "QUARANTINED_DROP";
      persist();
      ensureHudBadge();
      return { accepted: false, reason: "NO_TAPEWORM_QUARANTINE" };
    }
    STATE.sanitized += 1;
    compactEntropy(10);
    return { accepted: true, reason: "READ_ONLY_CLEAN" };
  }

  function toggleStarLock(headingDeg = 0) {
    STATE.starLocked = !STATE.starLocked;
    STATE.starHeadingDeg = ((headingDeg % 360) + 360) % 360;
    STATE.lastEvent = STATE.starLocked ? `STAR_LOCK_${STATE.starHeadingDeg}` : "STAR_UNLOCK";
    persist();
    ensureHudBadge();
    return STATE.starLocked;
  }

  function pollGamepad() {
    if (typeof navigator === "undefined" || typeof navigator.getGamepads !== "function") return;
    const pads = navigator.getGamepads() || [];
    const pad = Array.from(pads).find(Boolean);
    const nextConn = Boolean(pad);
    if (nextConn !== STATE.gamepadConnected) {
      STATE.gamepadConnected = nextConn;
      ensureHudBadge();
    }
    if (!pad) return;
    if (pad.buttons && pad.buttons[4] && pad.buttons[4].pressed) {
      toggleStarLock(0);
    }
    if (pad.buttons && pad.buttons[5] && pad.buttons[5].pressed) {
      sanitizeDrop("telemetry-pulse");
    }
  }

  function bindKeys() {
    window.addEventListener("keydown", (ev) => {
      if (ev.key === "g" || ev.key === "G") {
        toggleStarLock(0);
      } else if (ev.key === "c" || ev.key === "C") {
        sanitizeDrop("grid-shard");
      }
    });
  }

  restore();
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => {
      ensureHudBadge();
      bindKeys();
    }, { once: true });
  } else {
    ensureHudBadge();
    bindKeys();
  }

  setInterval(pollGamepad, 250);

  window.WolfScarabProtocol = Object.freeze({
    state: STATE,
    compactEntropy,
    sanitizeDrop,
    toggleStarLock
  });
})();
