const MASTER_SHEET_ID = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";
const ALLOWED_TABS = [
  "SPINE_RECEIPTS",
  "TELEMETRY_GATE",
  "BUSINESS_PACKETS",
  "NOTES_AND_FIX_WALL"
];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const raw = (e && e.postData && e.postData.contents) ? e.postData.contents : "{}";
    const body = JSON.parse(raw);

    if (body.dry_run === true) {
      return jsonOut({ ok: true, mode: "DRY_RUN_ACK", digest: body.bundle_digest_sha256 || "" });
    }
    if (body.uplink_allowed !== true) {
      return jsonOut({ ok: false, reason: "HELD_BY_GATE" });
    }

    const ss = SpreadsheetApp.openById(MASTER_SHEET_ID);
    const tabs = body.tabs || {};
    let rowsWritten = 0;

    for (const tabName of ALLOWED_TABS) {
      const rows = Array.isArray(tabs[tabName]) ? tabs[tabName] : [];
      if (!rows.length) continue;
      const sheet = ss.getSheetByName(tabName) || ss.insertSheet(tabName);
      for (const row of rows) {
        const values = Object.keys(row).sort().map(k => row[k]);
        sheet.appendRow(values);
        rowsWritten += 1;
      }
    }

    return jsonOut({ ok: true, rows_written: rowsWritten, digest: body.bundle_digest_sha256 || "" });
  } catch (err) {
    return jsonOut({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function jsonOut(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
