window.WolfAlerts = (() => {
  const KEY = "wolf_alert_feed_v1";
  const LEVELS = {
    LIFE_SAFETY: { rank: 4, color: "#8c1d24", label: "LIFE SAFETY" },
    SKY_SIGNAL:  { rank: 3, color: "#4a6f8a", label: "SKY SENTINEL" },
    DISPATCH:    { rank: 2, color: "#b59038", label: "BAY DISPATCH" },
    INFO:        { rank: 1, color: "#2f6f52", label: "SYSTEM" }
  };

  function load() {
    try { return JSON.parse(localStorage.getItem(KEY) || "[]"); }
    catch { return []; }
  }

  function push({ level = "INFO", source = "W.O.L.F.", title, body = "", ackRequired = false }) {
    const meta = LEVELS[level] || LEVELS.INFO;
    const item = {
      id: `ALRT-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 5)}`,
      ts: new Date().toISOString(),
      level,
      rank: meta.rank,
      color: meta.color,
      label: meta.label,
      source,
      title,
      body,
      ackRequired,
      acked: false
    };
    const feed = [item, ...load()].slice(0, 100);
    localStorage.setItem(KEY, JSON.stringify(feed));
    window.dispatchEvent(new CustomEvent("wolf:alert", { detail: item }));
    return item;
  }

  function ack(id) {
    const feed = load().map(x => x.id === id ? { ...x, acked: true, ackedAt: new Date().toISOString() } : x);
    localStorage.setItem(KEY, JSON.stringify(feed));
    return feed;
  }

  function mountBanner(selector = "#wolf-alert-rail") {
    const el = document.querySelector(selector);
    if (!el) return;
    const render = () => {
      const active = load().find(x => !x.acked);
      if (!active) {
        el.innerHTML = `<div style="padding:8px 12px;background:#0d1216;border:1px solid #2f6f52;color:#479c74;font-size:0.85rem;">ALERT RAIL // NOMINAL — Priority 1 Life-Safety & Priority 2 Sky Sentinel armed</div>`;
        return;
      }
      el.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 14px;background:#080b0e;border:1px solid ${active.color};border-left:5px solid ${active.color};">
          <div>
            <strong style="color:${active.color};">[${active.label}]</strong>
            <span style="margin-left:6px;font-weight:700;">${active.title}</span>
            <div style="font-size:0.85rem;color:#c9d4ce;">${active.source} · ${active.body}</div>
          </div>
          <button type="button" data-ack="${active.id}" style="background:${active.color};color:#e6ece8;border:0;padding:6px 12px;font-weight:700;">ACK</button>
        </div>
      `;
      const btn = el.querySelector("[data-ack]");
      if (btn) btn.onclick = () => { ack(btn.dataset.ack); render(); };
    };
    window.addEventListener("wolf:alert", render);
    render();
  }

  return { LEVELS, load, push, ack, mountBanner };
})();
