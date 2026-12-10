// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
const CANONICAL_SCHEMAS = {
  INTEL_STREAM: [
    "TIMESTAMP",
    "SIG",
    "NODE_ID",
    "COORD_LAT",
    "COORD_LONG",
    "SKYVIEW_URL",
    "METADATA",
    "STATUS",
  ],
  CLEAN_INTEL_RETURN: [
    "COMMAND_SIGNAL",
    "TIMESTAMP_LOG",
    "ORIGIN_ID",
    "DATA_PAYLOAD",
    "SYSTEM_STATUS",
    "GPS_COORDINATES",
    "IMAGE_ASSET_ID",
    "CONTACT_INTEL",
    "RESOURCE_TAGS",
    "FLEX_VAULT",
  ],
  safety: [
    "TIMESTAMP",
    "SIGNAL_TYPE",
    "ORIGIN_ID",
    "INTEL_PAYLOAD",
    "STATUS",
  ],
};

const TARGET_SHEET_TITLES = [
  "🌀🧬🙃🫠🧬🌀Drone_4",
  "🌀🧬🙃🫠🧬🌀Drone_4_B",
  "🌀🧬🙃🫠🧬🌀4",
  "space 1🌀🧬🙃🫠🧬🌀",
  "space 2🌀🧬🙃🫠🧬🌀",
  "space 3🌀🧬🙃🫠🧬🌀",
  "SPACE 4🌀🧬🙃🫠🧬🌀",
];

function openNativeSpreadsheets_(titles) {
  const found = [];
  titles.forEach((title) => {
    const files = DriveApp.getFilesByName(title);
    while (files.hasNext()) {
      const file = files.next();
      if (file.getMimeType() === MimeType.GOOGLE_SHEETS) {
        found.push(SpreadsheetApp.open(file));
      }
    }
  });
  return found;
}

function jsonOut(payload) {
  return ContentService.createTextOutput(JSON.stringify(payload)).setMimeType(
    ContentService.MimeType.JSON
  );
}

function ensureSheetStructure_(ss) {
  const report = [];

  const upperSafety = ss.getSheetByName("Safety");
  if (upperSafety && !ss.getSheetByName("safety")) {
    upperSafety.setName("safety");
  }

  Object.keys(CANONICAL_SCHEMAS).forEach((tabName) => {
    const expectedHeaders = CANONICAL_SCHEMAS[tabName];
    let sheet = ss.getSheetByName(tabName);
    if (!sheet) {
      sheet = ss.insertSheet(tabName);
      sheet.getRange(1, 1, 1, expectedHeaders.length).setValues([expectedHeaders]);
      sheet.setFrozenRows(1);
      report.push(`created:${tabName}`);
      return;
    }

    const lastCol = Math.max(sheet.getLastColumn(), expectedHeaders.length);
    const firstRow =
      sheet.getLastRow() > 0
        ? sheet.getRange(1, 1, 1, lastCol).getValues()[0].map((v) => String(v).trim())
        : [];

    const hasHeader =
      firstRow[0] === expectedHeaders[0] ||
      firstRow[0] === "COMMAND_SIGNAL" ||
      firstRow[0] === "TIMESTAMP";

    if (!hasHeader) {
      if (sheet.getLastRow() > 0) {
        sheet.insertRowBefore(1);
      }
      sheet.getRange(1, 1, 1, expectedHeaders.length).setValues([expectedHeaders]);
      sheet.setFrozenRows(1);
      report.push(`header_inserted:${tabName}`);
    } else if (
      tabName === "INTEL_STREAM" &&
      firstRow[5] === "METADATA" &&
      firstRow[6] === "STATUS"
    ) {
      sheet.getRange(1, 1, 1, expectedHeaders.length).setValues([expectedHeaders]);
      const lastRow = sheet.getLastRow();
      if (lastRow > 1) {
        const data = sheet.getRange(2, 1, lastRow - 1, 8).getValues();
        const repaired = data.map((r) => {
          const colF = String(r[5] || "");
          if (colF.startsWith("{")) {
            return [r[0], r[1], r[2], r[3], r[4], "", r[5], r[6]];
          }
          return r;
        });
        sheet.getRange(2, 1, repaired.length, 8).setValues(repaired);
      }
      report.push(`upgraded_8col:${tabName}`);
    }
  });

  const sheet1 = ss.getSheetByName("Sheet1");
  if (sheet1 && sheet1.getLastRow() === 0) {
    const d4Headers = CANONICAL_SCHEMAS.CLEAN_INTEL_RETURN;
    sheet1.getRange(1, 1, 1, d4Headers.length).setValues([d4Headers]);
    sheet1.setFrozenRows(1);
    report.push("initialized:Sheet1");
  }

  return report;
}

function doGet(e) {
  const action = (e && e.parameter && e.parameter.action) || "pull_skywatch";
  const books = openNativeSpreadsheets_(TARGET_SHEET_TITLES);

  if (action === "normalize_sheets") {
    const summary = {};
    books.forEach((ss) => {
      try {
        summary[ss.getName()] = ensureSheetStructure_(ss);
      } catch (err) {
        summary[ss.getName()] = `ERROR: ${err.message}`;
      }
    });
    return jsonOut({ status: "OK", action: "normalize_sheets", sheets_found: books.length, summary: summary });
  }

  if (action === "pull_skywatch") {
    const rows = [];
    books.forEach((ss) => {
      try {
        const tab = ss.getSheetByName("INTEL_STREAM") || ss.getSheetByName("Sheet1");
        if (!tab || tab.getLastRow() < 1) return;
        const values = tab.getDataRange().getValues();
        values.forEach((r) => {
          const line = r.map((c) => String(c ?? "").trim());
          if (line.some((c) => c !== "")) {
            rows.push(line);
          }
        });
      } catch (err) {
        // Skip unreadable tab
      }
    });
    return jsonOut({ status: "OK", sheets_found: books.length, count: rows.length, rows: rows });
  }

  return jsonOut({ status: "ERROR", message: `Unknown action: ${action}` });
}

function doPost(e) {
  let payload = {};
  try {
    payload = JSON.parse((e && e.postData && e.postData.contents) || "{}");
  } catch (err) {
    return jsonOut({ status: "ERROR", message: "Invalid JSON body" });
  }
  const action = payload.action || "ingest_drone4_batch";
  if (action !== "ingest_drone4_batch") {
    return jsonOut({ status: "ERROR", message: `Unsupported POST action: ${action}` });
  }
  const incomingRows = Array.isArray(payload.rows) ? payload.rows : [];
  if (incomingRows.length === 0) return jsonOut({ status: "OK", inserted: 0, updated: 0 });

  const headers = CANONICAL_SCHEMAS.CLEAN_INTEL_RETURN;
  const matrix = incomingRows.map((obj) => headers.map((h) => String(obj[h] ?? "")));
  const safetyRows = incomingRows
    .filter((obj) => String(obj.SYSTEM_STATUS || "").toUpperCase() === "AMBER")
    .map((obj) => [
      String(obj.TIMESTAMP_LOG || ""),
      String(obj.COMMAND_SIGNAL || "SKY_SIGNAL"),
      String(obj.ORIGIN_ID || "CITADEL_BASE"),
      String(obj.DATA_PAYLOAD || ""),
      String(obj.SYSTEM_STATUS || "AMBER"),
    ]);

  let insertedTotal = 0, updatedTotal = 0, safetyAddedTotal = 0, updatedSheets = 0;
  const droneBooks = openNativeSpreadsheets_(["🌀🧬🙃🫠🧬🌀Drone_4", "🌀🧬🙃🫠🧬🌀Drone_4_B"]);
  droneBooks.forEach((ss) => {
    try {
      ensureSheetStructure_(ss);
      const dest = ss.getSheetByName("CLEAN_INTEL_RETURN") || ss.getSheetByName("Sheet1");
      const lastRow = dest.getLastRow();
      const existingIndex = {};
      if (lastRow >= 2) {
        dest.getRange(2, 4, lastRow - 1, 1).getValues().forEach((r, i) => {
          const oid = String(r[0] || "").trim().split(/\s+/)[0];
          if (oid) existingIndex[oid] = i + 2;
        });
      }
      const toAppend = [];
      matrix.forEach((rowArr) => {
        const oid = String(rowArr[3] || "").trim().split(/\s+/)[0];
        if (oid && existingIndex[oid]) {
          dest.getRange(existingIndex[oid], 1, 1, headers.length).setValues([rowArr]);
          updatedTotal += 1;
        } else {
          toAppend.push(rowArr);
        }
      });
      if (toAppend.length > 0) {
        dest.getRange(dest.getLastRow() + 1, 1, toAppend.length, headers.length).setValues(toAppend);
        insertedTotal += toAppend.length;
      }
      if (safetyRows.length > 0) {
        const safetyTab = ss.getSheetByName("safety");
        if (safetyTab) {
          const sLast = safetyTab.getLastRow();
          const seen = new Set();
          if (sLast >= 2) {
            safetyTab.getRange(2, 4, sLast - 1, 1).getValues().forEach((r) => {
              const k = String(r[0] || "").trim().split(/\s+/)[0];
              if (k) seen.add(k);
            });
          }
          const fresh = safetyRows.filter((sr) => {
            const k = String(sr[3] || "").trim().split(/\s+/)[0];
            if (!k || seen.has(k)) return false;
            seen.add(k);
            return true;
          });
          if (fresh.length > 0) {
            safetyTab.getRange(safetyTab.getLastRow() + 1, 1, fresh.length, 5).setValues(fresh);
            safetyAddedTotal += fresh.length;
          }
        }
      }
      updatedSheets += 1;
    } catch (err) {}
  });
  return jsonOut({ status: "OK", inserted: insertedTotal, updated: updatedTotal, safety_routed: safetyAddedTotal, updated_sheets: updatedSheets });
}
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
