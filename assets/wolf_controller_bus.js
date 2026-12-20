(() => {
  const DEFAULT_PROFILE = {
    mode: "controller-first",
    allowFallbackPad: true,
    deadzone: 0.18,
    sequenceWindowMs: 420
  };

  function hasConnectedGamepad() {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    for (let i = 0; i < pads.length; i += 1) {
      if (pads[i] && pads[i].connected) return true;
    }
    return false;
  }

  function createControllerBus(opts = {}) {
    const cfg = Object.assign({}, DEFAULT_PROFILE, opts);
    const listeners = new Set();
    const prevButtons = new Map();
    const seqBuffer = [];
    let rafId = 0;
    let running = false;

    const emit = (event) => listeners.forEach((fn) => fn(event));

    const poll = () => {
      if (!running) return;
      const pads = navigator.getGamepads ? navigator.getGamepads() : [];
      for (let i = 0; i < pads.length; i += 1) {
        const gp = pads[i];
        if (!gp || !gp.connected) continue;
        const prev = prevButtons.get(gp.index) || [];
        const next = gp.buttons.map((b) => Boolean(b && b.pressed));
        next.forEach((pressed, idx) => {
          if (pressed && !prev[idx]) {
            const now = performance.now();
            seqBuffer.push({ idx, at: now });
            while (seqBuffer.length && now - seqBuffer[0].at > cfg.sequenceWindowMs) {
              seqBuffer.shift();
            }
            emit({ type: "button:down", index: idx, padIndex: gp.index, seq: seqBuffer.map((s) => s.idx) });
          } else if (!pressed && prev[idx]) {
            emit({ type: "button:up", index: idx, padIndex: gp.index });
          }
        });
        prevButtons.set(gp.index, next);
      }
      rafId = requestAnimationFrame(poll);
    };

    return {
      start() {
        if (running) return;
        running = true;
        rafId = requestAnimationFrame(poll);
      },
      stop() {
        running = false;
        if (rafId) cancelAnimationFrame(rafId);
      },
      isConnected: hasConnectedGamepad,
      shouldShowFallback() {
        return cfg.mode !== "controller-only" && cfg.allowFallbackPad && !hasConnectedGamepad();
      },
      on(fn) {
        listeners.add(fn);
        return () => listeners.delete(fn);
      }
    };
  }

  window.WOLFControllerBus = { createControllerBus, hasConnectedGamepad };
})();
