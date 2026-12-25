(() => {
  "use strict";

  const POOL_KEY = "wolf_shaolin_pool_36_v1";
  const CHAMBER_STICKERS = [
    { id: "SHAOLIN_RAIL_01", chamber: 1, title: "First Rail Guard", motif: "36-W-GOLD" },
    { id: "BANK_SPIRAL_09", chamber: 9, title: "Nine-Fold Bank", motif: "FIB-ARC" },
    { id: "SCARAB_POCKET_18", chamber: 18, title: "Scarab Compactor", motif: "NO-WORM" },
    { id: "CHAMBER_CROWN_36", chamber: 36, title: "Thirty-Sixth Seal", motif: "CITADEL-36" }
  ];

  const state = {
    chamber: 1,
    streak: 0,
    pocketsCleared: 0,
    bankCombos: 0,
    unlockedStickers: ["SHAOLIN_RAIL_01"],
    appliedSurfaces: {}
  };

  function clampChamber(n) {
    const v = Number(n) || 1;
    return ((v - 1 + 36) % 36) + 1;
  }

  function save() {
    try { localStorage.setItem(POOL_KEY, JSON.stringify(state)); } catch (_) {}
  }

  function load() {
    try {
      const raw = localStorage.getItem(POOL_KEY);
      if (!raw) return;
      const d = JSON.parse(raw);
      if (typeof d.chamber === "number") state.chamber = clampChamber(d.chamber);
      if (typeof d.streak === "number") state.streak = Math.max(0, d.streak | 0);
      if (typeof d.pocketsCleared === "number") state.pocketsCleared = Math.max(0, d.pocketsCleared | 0);
      if (typeof d.bankCombos === "number") state.bankCombos = Math.max(0, d.bankCombos | 0);
      if (Array.isArray(d.unlockedStickers)) state.unlockedStickers = Array.from(new Set(d.unlockedStickers.map(String)));
      if (d.appliedSurfaces && typeof d.appliedSurfaces === "object") state.appliedSurfaces = { ...d.appliedSurfaces };
    } catch (_) {}
  }

  function unlockForChamber(chamberNum) {
    for (const s of CHAMBER_STICKERS) {
      if (chamberNum >= s.chamber && !state.unlockedStickers.includes(s.id)) {
        state.unlockedStickers.push(s.id);
      }
    }
  }

  function recordShot({ pocketed = true, bank = false, payloadType = "cue-strike" } = {}) {
    if (/parasite|worm|inject|exec/i.test(String(payloadType))) {
      state.streak = 0;
      if (window.WolfScarabProtocol && typeof window.WolfScarabProtocol.sanitizeDrop === "function") {
        window.WolfScarabProtocol.sanitizeDrop({ type: payloadType });
      }
      save();
      return { ok: false, quarantined: true, state: { ...state } };
    }
    if (pocketed) {
      state.pocketsCleared += 1;
      state.streak += 1;
      if (bank) state.bankCombos += 1;
      if (state.streak % 3 === 0) state.chamber = clampChamber(state.chamber + 1);
      unlockForChamber(state.chamber);
      if (window.WolfScarabProtocol && typeof window.WolfScarabProtocol.compactEntropy === "function") {
        window.WolfScarabProtocol.compactEntropy(bank ? 18 : 10);
      }
    } else {
      state.streak = 0;
    }
    save();
    return { ok: true, quarantined: false, state: { ...state } };
  }

  function applyStickerToSurface(stickerId, selector) {
    if (!state.unlockedStickers.includes(stickerId)) return false;
    const el = typeof document !== "undefined" ? document.querySelector(selector) : null;
    if (!el) return false;
    state.appliedSurfaces[selector] = stickerId;
    el.setAttribute("data-wolf-sticker", stickerId);
    save();
    return true;
  }

  function setChamber(chamberNum) {
    state.chamber = clampChamber(chamberNum);
    unlockForChamber(state.chamber);
    save();
    return state.chamber;
  }

  load();
  window.WolfShaolinPool36 = Object.freeze({
    stickers: CHAMBER_STICKERS,
    state,
    setChamber,
    recordShot,
    applyStickerToSurface
  });
})();

/* WOLF_AI_SPEED_FACTOR */
window.__WOLF_GRID_SPEED = Object.assign({playerMultiplier:1.0,aiMultiplier:1.12,bucketPrefix:'vfn_grid_'}, window.__WOLF_GRID_SPEED || {});
