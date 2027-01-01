window.WolfWalkerHUD = (() => {
  const HUB_ID = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";

  function readLen(key) {
    try {
      const raw = JSON.parse(localStorage.getItem(key) || "[]");
      return Array.isArray(raw) ? raw.length : 0;
    } catch {
      return 0;
    }
  }

  function snapshot() {
    return {
      hub_id: HUB_ID,
      outbox: readLen("wolf_cortex_outbox_v1"),
      brain03_queue: readLen("wolf_brain03_sheet_queue_v1"),
      receipts: readLen("wolf_sidecar_receipts_v1"),
      quarantine: readLen("wolf_sidecar_quarantine_v1")
    };
  }

  function mount(selector = "#wolf-walker-hud") {
    const el = document.querySelector(selector);
    if (!el) return;

    const render = () => {
      const s = snapshot();
      el.innerHTML = `
        <div style="position:sticky;top:0;z-index:40;display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;padding:8px 12px;background:#080b0e;border:1px solid #2f6f52;border-left:3px solid #8c1d24;font-size:0.8rem;color:#e6ece8;">
          <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
            <strong style="color:#479c74;">WALKER HUD</strong>
            <span>OUTBOX: <b>${s.outbox}</b></span>
            <span>B03: <b>${s.brain03_queue}</b></span>
            <span>RCP: <b>${s.receipts}</b></span>
            <span style="color:${s.quarantine ? "#b59038" : "#b7c4bd"};">QRN: <b>${s.quarantine}</b></span>
          </div>
          <div style="display:flex;gap:6px;align-items:center;">
            <button type="button" data-walker-ping style="background:#0d1216;color:#e6ece8;border:1px solid #4a6f8a;padding:4px 8px;cursor:pointer;">Ping Left</button>
            <button type="button" data-walker-refresh style="background:#0d1216;color:#479c74;border:1px solid #2f6f52;padding:4px 8px;cursor:pointer;">Refresh</button>
          </div>
        </div>
      `;
      const pingBtn = el.querySelector("[data-walker-ping]");
      const refBtn = el.querySelector("[data-walker-refresh]");
      if (pingBtn) {
        pingBtn.onclick = () => {
          const env = { hub_id: HUB_ID, organ: "WALKER_HUD", side: "LEFT", ts: new Date().toISOString() };
          const accept = () => {
            if (window.WolfOrganismFunnel) WolfOrganismFunnel.funnel("WALKER_HUD", "LEFT", env);
            if (window.WolfSidecarShield) WolfSidecarShield.sealPacket("walker_hud", env);
          };
          if (window.WolfSidecarND) WolfSidecarND.guard(env, accept);
          else accept();
          render();
        };
      }
      if (refBtn) refBtn.onclick = render;
    };

    render();
    window.addEventListener("storage", render);
    window.addEventListener("chaos:tv_tune", render);
    window.addEventListener("chaos:fm_tune", render);
  }

  return { mount, snapshot };
})();
