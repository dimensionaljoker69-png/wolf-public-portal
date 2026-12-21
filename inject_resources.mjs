export function buildGasPayload(sheetId, tabName, categoryColors) {
  const safeSheetId = JSON.stringify(String(sheetId));
  const safeTabName = JSON.stringify(String(tabName || "ALIEN_DECK"));
  const safeColors = JSON.stringify(categoryColors || {});

  return [
    "function appendResourceBatch(rows) {",
    `  var ss = SpreadsheetApp.openById(${safeSheetId});`,
    `  var sheet = ss.getSheetByName(${safeTabName});`,
    `  if (!sheet) throw new Error("Missing sheet tab: " + ${safeTabName});`,
    "  var lastRow = sheet.getLastRow();",
    "  var existing = {};",
    "  if (lastRow >= 2) {",
    "    var colA = sheet.getRange(2, 1, lastRow - 1, 1).getValues();",
    "    for (var r = 0; r < colA.length; r++) {",
    "      var k = String(colA[r][0] || '').trim();",
    "      if (k) existing[k] = true;",
    "    }",
    "  }",
    `  var colors = ${safeColors};`,
    "  var toWrite = [], bgColors = [], skipped = 0;",
    "  for (var i = 0; i < rows.length; i++) {",
    "    var row = rows[i];",
    "    var id = String((row && row[0]) || '').trim();",
    "    if (!id || existing[id]) { skipped++; continue; }",
    "    existing[id] = true;",
    "    var c = colors[String((row && row[2]) || '').trim()] || '#FFFFFF';",
    "    toWrite.push(row);",
    "    bgColors.push(row.map(function () { return c; }));",
    "  }",
    "  if (toWrite.length) {",
    "    var rng = sheet.getRange(lastRow + 1, 1, toWrite.length, toWrite[0].length);",
    "    rng.setValues(toWrite);",
    "    rng.setBackgrounds(bgColors);",
    "  }",
    "  return { appended: toWrite.length, skipped: skipped };",
    "}"
  ].join("\n");
}
