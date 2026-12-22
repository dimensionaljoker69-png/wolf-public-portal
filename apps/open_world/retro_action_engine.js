(() => {
  "use strict";

  const STORE_KEY = "wolf_retro_action_v1";
  const ROSTER = ["CYCLOPS_ARC", "STORM_SURGE", "WOLVERINE_REND", "COLOSSUS_SLAM"];

  const state = {
    squadIndex: 0,
    comboCount: 0,
    hitStopMs: 0,
    buffer: [],
    lastAttack: null,
    quarantined: 0
  };

  function save() {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify({
        squadIndex: state.squadIndex,
        comboCount: state.comboCount,
        quarantined: state.quarantined
      }));
    } catch (_) {}
  }

  function load() {
    try {
      const raw = localStorage.getItem(STORE_KEY);
      if (!raw) return;
      const d = JSON.parse(raw);
      if (typeof d.squadIndex === "number") state.squadIndex = ((d.squadIndex % ROSTER.length) + ROSTER.length) % ROSTER.length;
      if (typeof d.comboCount === "number") state.comboCount = Math.max(0, d.comboCount | 0);
      if (typeof d.quarantined === "number") state.quarantined = Math.max(0, d.quarantined | 0);
    } catch (_) {}
  }

  function pushInput(token) {
    state.buffer.push({ token: String(token || ""), ts: Date.now() });
    if (state.buffer.length > 8) state.buffer.shift();
  }

  function swapSquad(step = 1) {
    state.squadIndex = (state.squadIndex + step + ROSTER.length) % ROSTER.length;
    state.hitStopMs = 45;
    pushInput("SWAP");
    save();
    return ROSTER[state.squadIndex];
  }

  function triggerMultiAttack({ mode = "CHAIN", targets = 1, payloadType = "retro-strike" } = {}) {
    if (/parasite|worm|inject|exec/i.test(String(payloadType))) {
      state.quarantined += 1;
      state.comboCount = 0;
      if (window.WolfScarabProtocol && typeof window.WolfScarabProtocol.sanitizeDrop === "function") {
        window.WolfScarabProtocol.sanitizeDrop({ type: payloadType });
      }
      save();
      return { ok: false, quarantined: true, state: { ...state } };
    }

    const cleanTargets = Math.max(1, Number(targets) || 1);
    const mult = mode === "TAG_SURGE" ? 2.2 : (mode === "SWEEP" ? 1.6 : 1.25);
    state.comboCount += cleanTargets;
    state.hitStopMs = mode === "TAG_SURGE" ? 90 : 55;
    state.lastAttack = {
      hero: ROSTER[state.squadIndex],
      mode,
      targets: cleanTargets,
      power: Number((cleanTargets * mult).toFixed(2))
    };
    pushInput(mode);

    if (window.WolfScarabProtocol && typeof window.WolfScarabProtocol.compactEntropy === "function") {
      window.WolfScarabProtocol.compactEntropy(Math.min(20, cleanTargets * 4));
    }
    save();
    return { ok: true, quarantined: false, attack: state.lastAttack, state: { ...state } };
  }

  load();
  window.WolfRetroActionEngine = Object.freeze({
    roster: ROSTER,
    state,
    pushInput,
    swapSquad,
    triggerMultiAttack
  });
})();
