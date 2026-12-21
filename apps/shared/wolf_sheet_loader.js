export const WOLF_MASTER_SHEET_ID = '1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI';

export async function loadWolfResources(opts = {}) {
  const sheetId = opts.sheetId || WOLF_MASTER_SHEET_ID;
  const manifestUrl = opts.manifestUrl || '/apps/shared/data/resources_manifest.json';

  try {
    const res = await fetch(manifestUrl, { cache: 'no-store' });
    if (res.ok) {
      const json = await res.json();
      const rows = Array.isArray(json.resources) ? json.resources : (Array.isArray(json) ? json : []);
      if (rows.length > 0) {
        return {
          ok: true,
          source: 'sheet-manifest',
          sheetId,
          syncedAt: json.synced_at || null,
          total: rows.length,
          rows
        };
      }
    }
  } catch (_) {}

  const gvizUrl = `https://docs.google.com/spreadsheets/d/${sheetId}/gviz/tq?tqx=out:json`;
  return {
    ok: false,
    source: 'manifest-pending',
    sheetId,
    gvizUrl,
    total: 0,
    rows: []
  };
}
