const MASTER_SHEET_ID = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";
const SHARED_SECRET_PROP = "WOLF_SHEETS_SHARED_SECRET";
const ALLOWED_TABS = [
  "SPINE_RECEIPTS",
  "TELEMETRY_GATE",
  "BUSINESS_PACKETS",
  "NOTES_AND_FIX_WALL"
];

const TAB_SCHEMAS = {
  SPINE_RECEIPTS: ["ts_epoch_ms", "branch", "head_sha", "spine_add_sha12", "ledger_digest", "bundle_digest_sha256"],
  TELEMETRY_GATE: ["ts_epoch_ms", "status", "source", "quorum_state", "uplink_allowed", "notes"],
  BUSINESS_PACKETS: ["ts_epoch_ms", "division", "packet_id", "status", "digest", "notes"],
  NOTES_AND_FIX_WALL: ["ts_epoch_ms", "category", "finding", "suggested_fix", "status"]
};

function safeEquals(a, b) {
  const sa = String(a || "");
  const sb = String(b || "");
  if (!sa.length || sa.length !== sb.length) return false;
  let diff = 0;
  for (let i = 0; i < sa.length; i += 1) {
    diff |= sa.charCodeAt(i) ^ sb.charCodeAt(i);
  }
  return diff === 0;
}

function verifyCallerAuth(e, body) {
  const expected = PropertiesService.getScriptProperties().getProperty(SHARED_SECRET_PROP);
  if (!expected) return { ok: false, reason: "AUTH_NOT_CONFIGURED" };
  const provided = (body && body.auth_secret) || (e && e.parameter && e.parameter.auth_secret) || "";
  if (!safeEquals(provided, expected)) return { ok: false, reason: "UNAUTHORIZED_CALLER" };
  return { ok: true };
}

function serializeCell(val) {
  if (val === undefined || val === null) return "";
  if (typeof val === "object") return JSON.stringify(val);
  return val;
}

function getOrInitHeaders(sheet, tabName, rows) {
  const lastRow = sheet.getLastRow();
  const lastCol = sheet.getLastColumn();
  let headers = [];
  if (lastRow > 0 && lastCol > 0) {
    headers = sheet.getRange(1, 1, 1, lastCol).getValues()[0].map(v => String(v || "").trim()).filter(Boolean);
  }
  if (!headers.length) headers = (TAB_SCHEMAS[tabName] || []).slice();
  const seen = {};
  headers.forEach(h => { seen[h] = true; });
  rows.forEach(row => {
    if (!row || typeof row !== "object") return;
    Object.keys(row).forEach(k => {
      if (!seen[k]) {
        headers.push(k);
        seen[k] = true;
      }
    });
  });
  if (!headers.length) return [];
  if (lastRow === 0) {
    sheet.appendRow(headers);
  } else if (headers.length > lastCol) {
    sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
  }
  return headers;
}

function doGet() {
  const configured = Boolean(PropertiesService.getScriptProperties().getProperty(SHARED_SECRET_PROP));
  return jsonOut({
    ok: true,
    service: "WOLF_SHEETS_RECEIVER",
    auth_configured: configured,
    allowed_tabs: ALLOWED_TABS
  });
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const raw = (e && e.postData && e.postData.contents) ? e.postData.contents : "{}";
    const body = JSON.parse(raw);

    const auth = verifyCallerAuth(e, body);
    if (!auth.ok) return jsonOut(auth);
    if (body.sheet_id && body.sheet_id !== MASTER_SHEET_ID) {
      return jsonOut({ ok: false, reason: "SHEET_ID_MISMATCH" });
    }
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
      const headers = getOrInitHeaders(sheet, tabName, rows);
      if (!headers.length) continue;
      for (const row of rows) {
        if (!row || typeof row !== "object") continue;
        sheet.appendRow(headers.map(col => serializeCell(row[col])));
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
