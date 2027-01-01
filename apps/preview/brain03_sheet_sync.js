window.WolfBrain03Sync = (() => {
  const QUEUE_KEY = "wolf_brain03_sheet_queue_v1";
  const HUB_ID = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";

  function loadQueue() {
    try { return JSON.parse(localStorage.getItem(QUEUE_KEY) || "[]"); }
    catch { return []; }
  }

  function enqueue(tab, record) {
    const item = {
      event_id: record.packet_id || record.id || `B3-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 5)}`,
      brain_id: "BRAIN_03",
      hub_id: HUB_ID,
      tab,
      ts: new Date().toISOString(),
      record
    };
    const next = [item, ...loadQueue()].slice(0, 1000);
    localStorage.setItem(QUEUE_KEY, JSON.stringify(next));
    return item;
  }

  function snapshotBays(bayKeys = ["bay02", "bay03", "bay04", "bay05"]) {
    let count = 0;
    for (const k of bayKeys) {
      const rows = JSON.parse(localStorage.getItem("wolf_packets_" + k) || "[]");
      for (const r of rows) { enqueue("BAY_LEDGER", { bay_key: k, ...r }); count += 1; }
    }
    const ads = JSON.parse(localStorage.getItem("wolf_house_ad_ledger_v1") || "[]");
    for (const a of ads) { enqueue("HOUSE_ADS_PROOF", a); count += 1; }
    return { queued: count, total_pending: loadQueue().length };
  }

  async function flush(endpointUrl) {
    const batch = loadQueue();
    if (!endpointUrl || !batch.length) return { sent: 0 };
    const res = await fetch(endpointUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ brain_id: "BRAIN_03", hub_id: HUB_ID, batch })
    });
    if (!res.ok) throw new Error(`Brain 03 sheet sync failed: ${res.status}`);
    localStorage.setItem(QUEUE_KEY, "[]");
    return { sent: batch.length };
  }

  return { HUB_ID, enqueue, snapshotBays, flush, loadQueue };
})();
