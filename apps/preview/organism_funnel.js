window.WolfOrganismFunnel = (() => {
  const MIN_FLUSH_MS = 300000;
  let lastFlushAttempt = 0;

  function funnel(organ, side, payload = {}) {
    const targetSide = side === "LEFT" ? "NODE_LEFT" : "NODE_RIGHT";
    const ctxEntry = window.WolfCortexBridge
      ? WolfCortexBridge.record(side, `ORGAN:${organ}`, payload)
      : null;

    if (window.WolfBrain03Sync) {
      const tab = targetSide === "NODE_LEFT" ? "COMMS_QUEUE" : "BUILD_MANIFESTS";
      WolfBrain03Sync.enqueue(tab, { organ, target_side: targetSide, payload });
    }
    return { target_side: targetSide, ctxEntry };
  }

  async function guardedFlush(endpointUrl, force = false) {
    const now = Date.now();
    if (!force && now - lastFlushAttempt < MIN_FLUSH_MS) {
      return { skipped: true, reason: "floor_throttle", retry_in_sec: Math.ceil((MIN_FLUSH_MS - (now - lastFlushAttempt)) / 1000) };
    }
    lastFlushAttempt = now;
    const cortexRes = window.WolfCortexBridge ? await WolfCortexBridge.flushToEndpoint(endpointUrl) : { sent: 0 };
    const brain03Res = window.WolfBrain03Sync ? await WolfBrain03Sync.flush(endpointUrl) : { sent: 0 };
    return { skipped: false, cortex: cortexRes, brain03: brain03Res };
  }

  return { funnel, guardedFlush, MIN_FLUSH_MS };
})();
