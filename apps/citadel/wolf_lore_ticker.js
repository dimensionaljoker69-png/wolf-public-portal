/* W.O.L.F. Passive Lore Ticker (non-blocking, zero audio/HUD collision) */
(() => {
  const LORE_URL = "../../manifests/wolf_punchlines.json";
  const ALLOWED_LANES = new Set(["hud_ticker", "punchline"]);

  function mountLore(line) {
    if (!line || document.getElementById("wolf-lore-pill")) return;
    const host = document.querySelector(".wolf-toastie-layer") || document.body;
    if (!host) return;
    const pill = document.createElement("div");
    pill.id = "wolf-lore-pill";
    pill.className = "hud-pill";
    pill.style.cssText =
      "font-size:12px;opacity:0.78;pointer-events:none;margin-top:4px;text-align:center;";
    pill.textContent = line;
    host.appendChild(pill);
  }

  async function init() {
    try {
      const res = await fetch(LORE_URL, { cache: "no-store" });
      if (!res.ok) return;
      const data = await res.json();
      const phrases = Array.isArray(data && data.phrases) ? data.phrases : [];
      const pool = phrases.filter(
        (p) => p && typeof p.line === "string" && ALLOWED_LANES.has(p.lane)
      );
      if (!pool.length) return;
      mountLore(pool[0].line);
    } catch (_) {
      /* Silent fallback: never block Citadel HUD or audio */
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();
