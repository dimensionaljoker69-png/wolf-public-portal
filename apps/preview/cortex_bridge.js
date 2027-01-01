window.WolfCortexBridge = (() => {
  const OUTBOX_KEY = "wolf_cortex_outbox_v1";
  const HUB_ID = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";

  function loadOutbox() {
    try { return JSON.parse(localStorage.getItem(OUTBOX_KEY) || "[]"); }
    catch { return []; }
  }

  function record(side, channel, payload) {
    const entry = {
      id: `CTX-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 5)}`,
      ts: new Date().toISOString(),
      hub_id: HUB_ID,
      side: side === "LEFT" ? "NODE_LEFT" : "NODE_RIGHT",
      channel,
      payload
    };
    const next = [entry, ...loadOutbox()].slice(0, 500);
    localStorage.setItem(OUTBOX_KEY, JSON.stringify(next));
    return entry;
  }

  async function flushToEndpoint(endpointUrl) {
    const batch = loadOutbox();
    if (!endpointUrl || !batch.length) return { sent: 0 };
    const res = await fetch(endpointUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hub_id: HUB_ID, events: batch })
    });
    if (!res.ok) throw new Error(`Cortex flush failed: ${res.status}`);
    localStorage.setItem(OUTBOX_KEY, "[]");
    return { sent: batch.length };
  }

  return { HUB_ID, record, loadOutbox, flushToEndpoint };
})();
