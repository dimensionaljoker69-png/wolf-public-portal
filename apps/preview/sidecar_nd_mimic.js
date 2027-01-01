window.WolfSidecarND = (() => {
  const Q_KEY = "wolf_sidecar_quarantine_v1";
  const HUB = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";

  function quarantine(reason, envelope) {
    const entry = {
      id: `QRN-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 5)}`,
      ts: new Date().toISOString(),
      hub_id: HUB,
      reason,
      envelope
    };
    let list = [];
    try { list = JSON.parse(localStorage.getItem(Q_KEY) || "[]"); } catch {}
    localStorage.setItem(Q_KEY, JSON.stringify([entry, ...list].slice(0, 250)));
    if (window.WolfAlerts) {
      WolfAlerts.push({ level: "SKY_SIGNAL", source: "SIDECAR_ND", title: `QUARANTINED // ${reason}`, body: "Blocked before outbox", ackRequired: false });
    }
    return entry;
  }

  function guard(envelope, onAccept) {
    const audit = window.WolfSidecarShield ? WolfSidecarShield.auditEnvelope(envelope) : { pass: true, issues: [] };
    if (!audit.pass) return { ok: false, record: quarantine(audit.issues.join(","), envelope) };
    return { ok: true, result: onAccept ? onAccept(envelope) : envelope };
  }

  return { guard, quarantine };
})();
