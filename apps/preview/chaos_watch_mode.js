window.ChaosWatchMode = (() => {
  const KEY = "wolf_chaos_watch_mode_v1";
  const presets = {
    casual: {
      hudCompact: true,
      showTelemetryCounters: false,
      suppressNonCriticalToasts: true,
      fmDefault: "432hz_bed",
      autoAdvance: true
    },
    ops: {
      hudCompact: false,
      showTelemetryCounters: true,
      suppressNonCriticalToasts: false,
      fmDefault: "radio_watch",
      autoAdvance: false
    }
  };

  function getProfile() {
    const mode = localStorage.getItem(KEY) === "ops" ? "ops" : "casual";
    return { mode, ...presets[mode] };
  }

  function setMode(mode) {
    const next = mode === "ops" ? "ops" : "casual";
    localStorage.setItem(KEY, next);
    const cfg = getProfile();
    if (window.ChaosMedia && cfg.fmDefault) {
      ChaosMedia.tuneFM(cfg.fmDefault, `watch_mode:${next}`);
    }
    window.dispatchEvent(new CustomEvent("chaos:watch_mode", { detail: cfg }));
    return cfg;
  }

  function applyToHUD(hudSelector = "#wolf-walker-hud") {
    const cfg = getProfile();
    const el = document.querySelector(hudSelector);
    if (!el) return cfg;
    el.dataset.watchMode = cfg.mode;
    el.querySelectorAll("span").forEach((sp) => {
      if (!cfg.showTelemetryCounters && /(OUTBOX|B03|RCP|QRN):/i.test(sp.textContent || "")) {
        sp.style.display = "none";
      } else {
        sp.style.display = "";
      }
    });
    return cfg;
  }

  return { getProfile, setMode, applyToHUD, presets };
})();
