(() => {
  const mount = document.getElementById("wolf-dispatch-board");
  if (!mount) return;

  const state = { scope: "ALL", sector: "ALL", query: "", data: null };

  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  function visibleRows() {
    if (!state.data || !Array.isArray(state.data.listings)) return [];
    const q = state.query.trim().toLowerCase();
    return state.data.listings.filter((item) => {
      if (state.scope !== "ALL" && item.scope !== state.scope) return false;
      if (state.sector !== "ALL" && item.sector !== state.sector) return false;
      if (!q) return true;
      return `${item.title} ${item.company} ${item.role} ${item.location} ${item.corridor} ${item.sector} ${item.scope} ${item.pay}`
        .toLowerCase()
        .includes(q);
    });
  }

  function render() {
    if (!state.data) {
      mount.innerHTML = `<div style="padding:1rem;border:1px solid #2b3a4a;border-radius:8px;background:#0d131a;color:#d7e3f0;">Loading W.O.L.F. Global Dispatch Exchange...</div>`;
      return;
    }
    const rows = visibleRows();
    const scopes = ["ALL", ...(state.data.corridors || ["WORLDWIDE", "NATIONWIDE", "NW-GA"])];
    const sectors = ["ALL", ...(state.data.sectors || [])];

    const scopeBtns = scopes
      .map(
        (s) =>
          `<button type="button" data-scope="${esc(s)}" style="padding:6px 12px;border-radius:6px;border:1px solid ${state.scope === s ? "#38bdf8" : "#2b3a4a"};background:${state.scope === s ? "#0c4a6e" : "#111922"};color:#f8fafc;cursor:pointer;font-weight:600;">${esc(s)}</button>`
      )
      .join(" ");

    const sectorOpts = sectors
      .map((sec) => `<option value="${esc(sec)}"${state.sector === sec ? " selected" : ""}>${esc(sec)}</option>`)
      .join("");

    const cards = rows.length
      ? rows
          .map(
            (r) => `
        <article style="padding:14px;border:1px solid #263545;border-radius:8px;background:#0f1722;display:flex;flex-direction:column;gap:6px;">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
            <strong style="color:#f8fafc;font-size:1.05rem;">#${esc(r.id)} ${esc(r.title)}</strong>
            <span style="padding:3px 9px;border-radius:999px;background:#064e3b;color:#6ee7b7;font-size:0.8rem;font-weight:700;">${esc(r.status)} &bull; ${esc(r.scope)}</span>
          </div>
          <div style="color:#93c5fd;font-size:0.9rem;">${esc(r.company)} &mdash; Sector: <strong>${esc(r.sector)}</strong> (${esc(r.role)})</div>
          <div style="color:#cbd5e1;font-size:0.9rem;">Corridor: ${esc(r.corridor)} | Hub: ${esc(r.location)} | Rate: <strong>${esc(r.pay)}</strong></div>
        </article>`
          )
          .join("")
      : `<div style="padding:14px;border:1px dashed #334155;border-radius:8px;color:#94a3b8;">No active dispatch entries match the selected filter.</div>`;

    mount.innerHTML = `
      <section aria-label="W.O.L.F. Global Dispatch Exchange" style="margin:1.25rem 0;padding:1.1rem;border:1px solid #1e293b;border-radius:10px;background:#090e14;color:#e2e8f0;font-family:system-ui,-apple-system,sans-serif;">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;">
          <div>
            <h2 style="margin:0;font-size:1.15rem;color:#38bdf8;">${esc(state.data.hub)}</h2>
            <small style="color:#94a3b8;">Active Open Lanes: ${rows.length} of ${state.data.listings.length} | Synced UTC: ${esc(state.data.updated_utc)}</small>
          </div>
          <button type="button" id="wolf-dispatch-refresh" style="padding:6px 12px;border-radius:6px;border:1px solid #38bdf8;background:#0f172a;color:#38bdf8;cursor:pointer;font-weight:600;">Sync Live Feed</button>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px;">
          ${scopeBtns}
          <select id="wolf-dispatch-sector" aria-label="Filter by sector" style="padding:6px 10px;border-radius:6px;border:1px solid #2b3a4a;background:#111922;color:#f8fafc;">${sectorOpts}</select>
          <input id="wolf-dispatch-search" type="search" value="${esc(state.query)}" aria-label="Search lanes, trades, supply, or hubs" title="Search lanes, trades, supply, or hubs" style="flex:1;min-width:190px;padding:6px 10px;border-radius:6px;border:1px solid #2b3a4a;background:#111922;color:#f8fafc;" />
        </div>
        <div style="display:grid;gap:10px;">${cards}</div>
      </section>`;

    mount.querySelectorAll("button[data-scope]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.scope = btn.getAttribute("data-scope") || "ALL";
        render();
      });
    });
    const sectorEl = document.getElementById("wolf-dispatch-sector");
    if (sectorEl) sectorEl.addEventListener("change", (e) => { state.sector = e.target.value; render(); });
    const searchEl = document.getElementById("wolf-dispatch-search");
    if (searchEl) {
      searchEl.addEventListener("input", (e) => {
        const pos = e.target.selectionStart || 0;
        state.query = e.target.value;
        render();
        const next = document.getElementById("wolf-dispatch-search");
        if (next) { next.focus(); next.setSelectionRange(pos, pos); }
      });
    }
    const refreshBtn = document.getElementById("wolf-dispatch-refresh");
    if (refreshBtn) refreshBtn.addEventListener("click", loadFeed);
  }

  async function loadFeed() {
    try {
      const res = await fetch("assets/worldwide_dispatch.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      state.data = await res.json();
      render();
    } catch (err) {
      mount.innerHTML = `<div style="padding:1rem;border:1px solid #7f1d1d;border-radius:8px;background:#1c0a0a;color:#fca5a5;">Dispatch feed error: ${esc(err.message)}</div>`;
    }
  }

  render();
  loadFeed();
})();
