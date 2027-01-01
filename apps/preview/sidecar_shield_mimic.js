window.WolfSidecarShield = (() => {
  const RECEIPTS_KEY = "wolf_sidecar_receipts_v1";
  const EXPECTED_HUB = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";

  async function sha256Hex(text) {
    if (crypto && crypto.subtle) {
      const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
      return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, "0")).join("");
    }
    let h = 2166136261;
    for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 16777619); }
    return (h >>> 0).toString(16).padStart(8, "0");
  }

  function loadReceipts() {
    try { return JSON.parse(localStorage.getItem(RECEIPTS_KEY) || "[]"); }
    catch { return []; }
  }

  async function sealPacket(sidecar, payload) {
    if (!payload || typeof payload !== "object") {
      return { ok: false, reason: "invalid_payload" };
    }
    const prev = loadReceipts()[0];
    const prevHash = prev ? prev.hash : "GENESIS";
    const canonical = JSON.stringify({ sidecar, prevHash, payload });
    const hash = await sha256Hex(canonical);
    const receipt = {
      receipt_id: `RCP-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 5)}`,
      ts: new Date().toISOString(),
      hub_id: EXPECTED_HUB,
      sidecar,
      prev_hash: prevHash,
      hash
    };
    const next = [receipt, ...loadReceipts()].slice(0, 500);
    localStorage.setItem(RECEIPTS_KEY, JSON.stringify(next));
    return { ok: true, receipt };
  }

  function auditEnvelope(env = {}) {
    const issues = [];
    if (env.hub_id && env.hub_id !== EXPECTED_HUB) issues.push("hub_id_mismatch");
    if (typeof env.bay_key === "string" && /^bay0[2-5]$/.test(env.bay_key) && env.mutate_locked === true) {
      issues.push("locked_customer_bay_mutation_blocked");
    }
    return { pass: issues.length === 0, issues };
  }

  return { sealPacket, auditEnvelope, loadReceipts, EXPECTED_HUB };
})();
