export async function loadWolfBoard(options = {}) {
  const manifestUrl = options.manifestUrl || "/manifests/wolf_board_consolidated.json";
  const allowAdmin = Boolean(options.allowAdmin);
  const res = await fetch(manifestUrl, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`WOLF_BOARD_FETCH_FAILED:${res.status}`);
  }
  const data = await res.json();
  const rawRecords = Array.isArray(data.records) ? data.records : [];
  const records = rawRecords
    .filter((r) => allowAdmin || r.layer !== "L3_Overwatch_Admin")
    .sort((a, b) => (a.board_order || 0) - (b.board_order || 0));

  return {
    schemaVersion: data.schemaVersion || "unknown",
    boardSha256: data.boardSha256 || "",
    offlineZimStatus: data.offlineZimStatus || "OFFLINE_ZIM_UNVERIFIED",
    defaultStateFilter: "ALL",
    totalPublicRecords: records.length,
    records,
  };
}
