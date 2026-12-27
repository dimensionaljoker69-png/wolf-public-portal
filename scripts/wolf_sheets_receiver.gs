const MASTER_SHEET_ID = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";
const SHARED_SECRET_PROP = "WOLF_SHEETS_SHARED_SECRET";
const ALLOWED_TABS = [
  "SPINE_RECEIPTS",
  "TELEMETRY_GATE",
  "BUSINESS_PACKETS",
  "NOTES_AND_FIX_WALL",
  "ACTIVE_DISPATCH",
  "DRIVER_HEARTBEATS",
  "DVIR_BOL_LOGS"
];

const TAB_SCHEMAS = {
  SPINE_RECEIPTS: ["ts_epoch_ms", "branch", "head_sha", "spine_add_sha12", "ledger_digest", "bundle_digest_sha256"],
  TELEMETRY_GATE: ["ts_epoch_ms", "status", "source", "quorum_state", "uplink_allowed", "notes"],
  BUSINESS_PACKETS: ["ts_epoch_ms", "division", "packet_id", "status", "digest", "notes"],
  NOTES_AND_FIX_WALL: ["ts_epoch_ms", "category", "finding", "suggested_fix", "status"],
  ACTIVE_DISPATCH: ["ts_epoch_ms", "load_id", "corridor", "sector", "origin", "destination", "stops_json", "driver_id", "status", "notes"],
  DRIVER_HEARTBEATS: ["ts_epoch_ms", "driver_id", "load_id", "lat", "lng", "corridor", "hos_state", "qr_jti", "status"],
  DVIR_BOL_LOGS: ["ts_epoch_ms", "load_id", "driver_id", "record_type", "dvir_status", "bol_ref", "photo_digest", "notes"]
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

function runQueuedSheetCleanup(dryRun) {
  const isDry = dryRun !== false;
  const lock = LockService.getScriptLock();
  lock.waitLock(15000);
  const report = { dry_run: isDry, ts_utc: new Date().toISOString(), actions: [] };

  try {
    const ss = SpreadsheetApp.openById(MASTER_SHEET_ID);

    // Action 1: Archive & lock stale FSS rows 8 & 24 in Supliers_Suplies
    const supSheet = ss.getSheetByName("Supliers_Suplies");
    if (supSheet) {
      const targetRows = [24, 8].filter(r => r <= supSheet.getLastRow());
      const archived = [];
      if (targetRows.length) {
        const archiveTab = ss.getSheetByName("ARCHIVE_SUPLIERS_SUPLIES") || (!isDry ? ss.insertSheet("ARCHIVE_SUPLIERS_SUPLIES") : null);
        const colCount = Math.max(1, supSheet.getLastColumn());
        targetRows.forEach(r => {
          const vals = supSheet.getRange(r, 1, 1, colCount).getValues()[0];
          archived.push({ row: r, preview: String(vals[0] || "") });
          if (!isDry && archiveTab) {
            archiveTab.appendRow([report.ts_utc, "ARCHIVE_LOCK_ROW_" + r].concat(vals));
            supSheet.deleteRow(r);
          }
        });
      }
      report.actions.push({ target: "Supliers_Suplies", action: "ARCHIVE_LOCK", matched: archived });
    } else {
      report.actions.push({ target: "Supliers_Suplies", status: "TAB_NOT_IN_MASTER_BOOK" });
    }

    // Action 2: Deduplicate RES-016..021 and RES-262..272 in Resource hub 2.0 V2
    const resSheet = ss.getSheetByName("Resource hub 2.0 V2");
    if (resSheet && resSheet.getLastRow() > 1) {
      const data = resSheet.getDataRange().getValues();
      const targetIdRe = /^RES-(?:01[6-9]|02[01]|26[2-9]|27[0-2])$/;
      const seenIds = {};
      const dupRows = [];
      for (let i = 1; i < data.length; i += 1) {
        const rowHit = data[i].find(cell => targetIdRe.test(String(cell || "").trim()));
        if (!rowHit) continue;
        const key = String(rowHit).trim();
        if (seenIds[key]) {
          dupRows.push({ row: i + 1, id: key });
        } else {
          seenIds[key] = i + 1;
        }
      }
      if (!isDry) {
        dupRows.slice().reverse().forEach(item => resSheet.deleteRow(item.row));
      }
      report.actions.push({ target: "Resource hub 2.0 V2", action: "DEDUPE_IN_PLACE", duplicates: dupRows });
    } else {
      report.actions.push({ target: "Resource hub 2.0 V2", status: "TAB_NOT_IN_MASTER_BOOK" });
    }

    // Action 3: Flag overdue 2025 Equipment_Maintenance rows in [MASTER_03] Arborist & Tree Care Operations
    const arbSheet = ss.getSheetByName("[MASTER_03] Arborist & Tree Care Operations");
    if (arbSheet && arbSheet.getLastRow() > 1) {
      const data = arbSheet.getDataRange().getValues();
      const headers = data[0].map(h => String(h || "").trim());
      let statusCol = headers.indexOf("PPE_Refresh_Status") + 1;
      const flagged = [];
      if (!isDry && statusCol === 0) {
        statusCol = headers.length + 1;
        arbSheet.getRange(1, statusCol).setValue("PPE_Refresh_Status");
      }
      for (let i = 1; i < data.length; i += 1) {
        const rowStr = data[i].map(v => String(v || "")).join(" ");
        if (/\b2025\b/.test(rowStr)) {
          flagged.push(i + 1);
          if (!isDry && statusCol > 0) {
            arbSheet.getRange(i + 1, statusCol).setValue("PPE_INSPECTION_REFRESH_REQUIRED (" + report.ts_utc.slice(0, 10) + ")");
          }
        }
      }
      report.actions.push({ target: "[MASTER_03] Arborist & Tree Care Operations", action: "PPE_INSPECTION_REFRESH", flagged_rows: flagged });
    } else {
      report.actions.push({ target: "[MASTER_03] Arborist & Tree Care Operations", status: "TAB_NOT_IN_MASTER_BOOK" });
    }

    Logger.log(JSON.stringify(report, null, 2));
    return report;
  } finally {
    lock.releaseLock();
  }
}

function runQueuedSheetCleanupLive() {
  return runQueuedSheetCleanup(false);
}

function jsonOut(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
