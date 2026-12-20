import { loadWolfBoard } from "./wolf_board_loader.js";

export async function mountWolfBoard(options = {}) {
  const selectEl = options.selectEl || null;
  const listEl = options.listEl || null;
  const statusEl = options.statusEl || null;
  const board = await loadWolfBoard({ allowAdmin: false });

  if (statusEl) {
    const zimState = board.offlineZimStatus || "OFFLINE_ZIM_UNVERIFIED";
    statusEl.textContent = `Board ${board.schemaVersion} · ${board.totalPublicRecords} public records · ZIM: ${zimState} (911/988/211 supersede)`;
    statusEl.dataset.zimStatus = zimState;
  }

  const states = Array.from(new Set(board.records.map((r) => r.state).filter(Boolean))).sort();
  if (selectEl) {
    selectEl.replaceChildren();
    const allOpt = document.createElement("option");
    allOpt.value = "ALL";
    allOpt.textContent = "All Listed States";
    selectEl.appendChild(allOpt);
    for (const st of states) {
      const opt = document.createElement("option");
      opt.value = st;
      opt.textContent = st;
      selectEl.appendChild(opt);
    }
    selectEl.value = "ALL";
  }

  const render = (stateFilter = "ALL") => {
    if (!listEl) return;
    const rows = stateFilter === "ALL"
      ? board.records
      : board.records.filter((r) => r.state === stateFilter);
    listEl.innerHTML = rows.map((r) => {
      const phone = r.phone ? ` · ${r.phone}` : "";
      const county = r.county ? ` (${r.county})` : "";
      return `<article class="wolf-board-card" data-layer="${r.layer}" data-state="${r.state}"><strong>#${r.board_order} ${r.org}</strong><span>${r.state}${county} · ${r.category}${phone}</span></article>`;
    }).join("");
  };

  render("ALL");
  if (selectEl) {
    selectEl.addEventListener("change", () => render(selectEl.value));
  }
  return board;
}
