// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
export function buildStoryOverlayEntry(warriorPayload, { chapter = 1, title = "", beats = [] } = {}) {
  const cleanBeats = Array.isArray(beats) ? beats.map((b) => String(b).trim()).filter(Boolean) : [];
  return {
    schema: "wolf.dreams_of_chaos.overlay.v1",
    canon_locked: true,
    chapter_anchor: Number(chapter) || 1,
    author_callsign: warriorPayload?.callsign || "ANON_WARRIOR",
    lane: warriorPayload?.lane || "open-dispatch",
    title: String(title || "").trim() || `Side Arc — Ch.${Number(chapter) || 1}`,
    beats: cleanBeats,
    volley_ref: warriorPayload?.volley || null,
    created_at: new Date().toISOString(),
  };
}

export function appendLocalStoryOverlay(storageKey, entry) {
  if (typeof localStorage === "undefined") return [];
  const current = JSON.parse(localStorage.getItem(storageKey) || "[]");
  current.push(entry);
  localStorage.setItem(storageKey, JSON.stringify(current));
  return current;
}
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
