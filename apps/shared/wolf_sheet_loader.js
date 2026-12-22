export async function loadWolfResources() {
  const res = await fetch('/apps/shared/data/resources_manifest.json', { cache: 'no-store' });
  const data = await res.json();
  if (!data.sharded || !Array.isArray(data.shards)) {
    const rows = Array.isArray(data.resources) ? data.resources : [];
    return { total: rows.length, resources: rows, meta: data };
  }
  const chunks = await Promise.all(
    data.shards.map(async (s) => {
      const r = await fetch(s.file, { cache: 'no-store' });
      const j = await r.json();
      return Array.isArray(j.resources) ? j.resources : [];
    })
  );
  const resources = chunks.flat();
  return { total: resources.length, resources, meta: data };
}
