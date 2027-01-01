window.WolfFieldAdminGate = (() => {
  const NOTES_KEY = "wolf_field_notes_v1";
  const HUB_ID = "1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI";

  function loadNotes() {
    try { return JSON.parse(localStorage.getItem(NOTES_KEY) || "[]"); }
    catch { return []; }
  }

  function saveNotes(list) {
    localStorage.setItem(NOTES_KEY, JSON.stringify(list.slice(0, 500)));
  }

  async function addNote({ tag = "SITE", bayRef = "BAY-06", text = "", side = "LEFT" }) {
    const clean = String(text || "").trim();
    if (!clean) return null;
    const note = {
      id: `FN-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 5)}`,
      ts: new Date().toISOString(),
      hub_id: HUB_ID,
      tag,
      bay_ref: bayRef,
      status: "OPEN",
      text: clean
    };
    const next = [note, ...loadNotes()];
    saveNotes(next);

    if (window.WolfOrganismFunnel) {
      window.WolfOrganismFunnel.funnel("FIELD_ADMIN_GATE", side, note);
    }
    if (window.WolfSidecarShield) {
      await window.WolfSidecarShield.sealPacket("field_admin_gate", note);
    }
    return note;
  }

  function toggleStatus(id) {
    const next = loadNotes().map(n => n.id === id ? { ...n, status: n.status === "OPEN" ? "FIXED" : "OPEN" } : n);
    saveNotes(next);
    return next;
  }

  function mount(selector = "#wolf-admin-gate") {
    const root = document.querySelector(selector);
    if (!root) return;

    const render = () => {
      const notes = loadNotes();
      root.innerHTML = `
        <section class="wolf-panel" style="padding:12px;display:grid;gap:10px;">
          <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:center;">
            <strong style="color:#479c74;">FIELD ADMIN GATE // ACTIVE BUILD &amp; NOTES</strong>
            <span style="font-size:0.8rem;color:#b7c4bd;">OPEN: ${notes.filter(n => n.status === "OPEN").length} · TOTAL: ${notes.length}</span>
          </div>
          <form id="fnForm" style="display:grid;gap:8px;">
            <div style="display:flex;flex-wrap:wrap;gap:6px;">
              <select id="fnTag" style="background:#080b0e;color:#e6ece8;border:1px solid #4a6f8a;padding:6px;">
                <option value="SITE">SITE</option>
                <option value="HAZARD">HAZARD</option>
                <option value="RIG">RIG</option>
                <option value="FIX">FIX</option>
                <option value="TURBOTINKER">TURBOTINKER</option>
              </select>
              <input id="fnBay" value="BAY-06" style="width:96px;background:#080b0e;color:#e6ece8;border:1px solid #4a6f8a;padding:6px;" />
              <select id="fnSide" style="background:#080b0e;color:#e6ece8;border:1px solid #4a6f8a;padding:6px;">
                <option value="LEFT">NODE_LEFT</option>
                <option value="RIGHT">NODE_RIGHT</option>
              </select>
            </div>
            <div style="display:flex;gap:6px;">
              <input id="fnText" placeholder="Spot, note, part, or fix while moving..." style="flex:1;background:#080b0e;color:#e6ece8;border:1px solid #2f6f52;padding:8px;" />
              <button type="submit" style="background:#2f6f52;color:#e6ece8;border:0;padding:8px 12px;cursor:pointer;">LOG</button>
            </div>
          </form>
          <div style="display:grid;gap:6px;">
            ${notes.slice(0, 25).map(n => `
              <div style="display:flex;justify-content:space-between;gap:8px;align-items:center;padding:8px;background:#080b0e;border-left:3px solid ${n.status === "OPEN" ? "#b59038" : "#479c74"};font-size:0.85rem;">
                <div>
                  <strong style="color:#b59038;">[${n.tag}]</strong> <span style="color:#4a6f8a;">${n.bay_ref}</span> — ${n.text}
                </div>
                <button type="button" data-fn-toggle="${n.id}" style="background:#0d1216;color:#e6ece8;border:1px solid #4a6f8a;padding:4px 8px;cursor:pointer;">${n.status}</button>
              </div>
            `).join("")}
          </div>
        </section>
      `;

      const form = root.querySelector("#fnForm");
      form.onsubmit = async (e) => {
        e.preventDefault();
        const textEl = root.querySelector("#fnText");
        await addNote({
          tag: root.querySelector("#fnTag").value,
          bayRef: root.querySelector("#fnBay").value,
          side: root.querySelector("#fnSide").value,
          text: textEl.value
        });
        textEl.value = "";
        render();
      };

      root.querySelectorAll("[data-fn-toggle]").forEach(btn => {
        btn.onclick = () => { toggleStatus(btn.dataset.fnToggle); render(); };
      });
    };

    render();
  }


  function exportJSON() {
    return JSON.stringify(loadNotes(), null, 2);
  }

  function exportCSV() {
    const rows = loadNotes();
    const esc = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
    const header = ["id", "ts", "tag", "bay_ref", "status", "text"].join(",");
    const lines = rows.map(r => [r.id, r.ts, r.tag, r.bay_ref, r.status, r.text].map(esc).join(","));
    return [header, ...lines].join("\n");
  }

  return { addNote, toggleStatus, loadNotes, exportJSON, exportCSV, mount };
})();
