window.ChaosMedia = (() => {
  const state = {
    tvBrand: "Chaos TV",
    fmBrand: "Chaos FM",
    activeBand: "BAND-04",
    fmMode: "432hz_bed",
    muted: false
  };

  function tuneTV(bandId, slotId = "") {
    state.activeBand = bandId;
    if (window.WolfCortexBridge) {
      const side = (bandId === "BAND-01" || bandId === "BAND-02" || bandId === "BAND-05") ? "LEFT" : "RIGHT";
      WolfCortexBridge.record(side, "CHAOS_TV", { band: bandId, slot: slotId });
    }
    window.dispatchEvent(new CustomEvent("chaos:tv_tune", { detail: { ...state, slotId } }));
    return { ...state };
  }

  function tuneFM(mode = "432hz_bed", label = "") {
    state.fmMode = mode;
    if (window.WolfCortexBridge) {
      WolfCortexBridge.record("LEFT", "CHAOS_FM", { mode, label });
    }
    window.dispatchEvent(new CustomEvent("chaos:fm_tune", { detail: { ...state, label } }));
    return { ...state };
  }

  return { state, tuneTV, tuneFM };
})();
