function appendResourceBatch(rows, optTabName) {
  var TAB_NAME = optTabName || "ALIEN_DECK";
  var ss = SpreadsheetApp.openById("1oxMuB_QOues6NIu1i8WZesajv4JWsY22QrDKyt1yj4c");
  var sheet = ss.getSheetByName(TAB_NAME);
  if (!sheet) {
    throw new Error("Missing target sheet tab: " + TAB_NAME);
  }

  var lastRow = sheet.getLastRow();
  var existing = {};
  if (lastRow >= 2) {
    var colA = sheet.getRange(2, 1, lastRow - 1, 1).getValues();
    for (var r = 0; r < colA.length; r++) {
      var val = String(colA[r][0] || "").trim();
      if (val !== "") existing[val] = true;
    }
  }

  var colors = {
    "Government & Public Safety": "#E6DBB2",
    "Child & Youth Advocacy": "#DFDF96",
    "Food Assistance": "#77D777",
    "Education": "#AEC6CF",
    "Healthcare & Wellness": "#FF6961"
  };

  var toWrite = [];
  var bgColors = [];
  var skipped = 0;

  for (var i = 0; i < rows.length; i++) {
    var row = rows[i];
    var id = String((row && row[0]) || "").trim();
    if (!id || existing[id]) {
      skipped++;
      continue;
    }
    existing[id] = true;

    var category = String((row && row[2]) || "").trim();
    var c = colors[category] || "#FFFFFF";
    toWrite.push(row);
    bgColors.push(row.map(function () { return c; }));
  }

  if (toWrite.length > 0) {
    var startRow = lastRow + 1;
    var numCols = toWrite[0].length;
    var targetRange = sheet.getRange(startRow, 1, toWrite.length, numCols);
    targetRange.setValues(toWrite);
    targetRange.setBackgrounds(bgColors);
  }

  return { appended: toWrite.length, skipped: skipped };
}
