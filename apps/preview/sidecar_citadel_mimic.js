window.WolfSidecarCitadel = (() => {
  function bindComboAndRoll({ comboId, rollResult, side = "LEFT" }) {
    const event = {
      kind: "CITADEL_SIDECAR_EVENT",
      ts: new Date().toISOString(),
      combo_id: comboId || null,
      outcome: rollResult?.outcome || "ROLL_ONLY",
      rift_charge: rollResult?.roll?.rift_charge ?? 0,
      audio_ratio: rollResult?.audioRatio ?? 0.9818181818
    };
    if (window.WolfOrganismFunnel) {
      window.WolfOrganismFunnel.funnel("CITADEL_SIDECAR", side, event);
    }
    if (window.WolfSidecarShield) {
      window.WolfSidecarShield.sealPacket("citadel_sidecar", event);
    }
    return event;
  }

  return { bindComboAndRoll };
})();
