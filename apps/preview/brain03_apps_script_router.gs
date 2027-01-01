function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const body = JSON.parse((e && e.postData && e.postData.contents) || "{}");
    const ss = SpreadsheetApp.openById(body.hub_id || "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI");
    const allowed = {
      BAY_LEDGER: ["event_id", "ts", "brain_id", "bay_key", "packet_id", "rev", "client", "base_quote", "deposit_amount", "status"],
      HOUSE_ADS_PROOF: ["event_id", "ts", "brain_id", "id", "title", "bay_ref", "placement"],
      COMMS_QUEUE: ["event_id", "ts", "brain_id", "organ", "target_side", "payload_json"],
      BUILD_MANIFESTS: ["event_id", "ts", "brain_id", "organ", "target_side", "payload_json"]
    };
    const batch = Array.isArray(body.batch) ? body.batch : (Array.isArray(body.events) ? body.events : []);
    let written = 0;

    for (const item of batch) {
      const tabName = allowed[item.tab] ? item.tab : "QUARANTINE_BRAIN03";
      const sheet = ss.getSheetByName(tabName) || ss.insertSheet(tabName);
      const headers = allowed[tabName] || ["event_id", "ts", "brain_id", "raw_json"];
      if (sheet.getLastRow() === 0) sheet.appendRow(headers);

      const rec = item.record || item.payload || {};
      const rowMap = {
        event_id: item.event_id || item.id || "",
        ts: item.ts || new Date().toISOString(),
        brain_id: body.brain_id || item.brain_id || "BRAIN_03",
        bay_key: rec.bay_key || "",
        packet_id: rec.packet_id || "",
        rev: rec.rev || "",
        client: rec.client || "",
        base_quote: rec.base_quote || "",
        deposit_amount: rec.deposit_amount || "",
        status: rec.status || "",
        id: rec.id || "",
        title: rec.title || "",
        bay_ref: rec.bay_ref || "",
        placement: rec.placement || "",
        organ: rec.organ || item.channel || "",
        target_side: rec.target_side || item.side || "",
        payload_json: JSON.stringify(rec.payload || rec),
        raw_json: JSON.stringify(item)
      };
      sheet.appendRow(headers.map(h => rowMap[h] ?? ""));
      written += 1;
    }

    return ContentService.createTextOutput(JSON.stringify({ ok: true, written }))
      .setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}
