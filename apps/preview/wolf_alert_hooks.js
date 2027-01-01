window.WolfAlertHooks = (() => {
  function emitBay(bay, action, detail = "") {
    if (!window.WolfAlerts) return;
    return WolfAlerts.push({
      level: action === "dispatched" ? "DISPATCH" : "INFO",
      source: bay,
      title: `${bay} — ${action.toUpperCase()}`,
      body: detail,
      ackRequired: false
    });
  }

  function emitCombat(result) {
    if (!window.WolfAlerts || !result) return;
    const level = result.outcome === "GOD_KING_INFINITY_HOLD" ? "SKY_SIGNAL" : "DISPATCH";
    return WolfAlerts.push({
      level,
      source: "CITADEL_DICE",
      title: result.outcome,
      body: `Roll total ${result.roll?.total ?? "?"} | rift=${result.roll?.rift_charge ?? 0}`,
      ackRequired: false
    });
  }

  function attachAll(selectors = ["#wolf-alert-rail"]) {
    if (!window.WolfAlerts) return;
    for (const sel of selectors) WolfAlerts.mountBanner(sel);
  }

  return { emitBay, emitCombat, attachAll };
})();
