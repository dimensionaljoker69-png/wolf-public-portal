(() => {
  "use strict";
  const COOLDOWN_MS = 400;
  let lastRollAt = 0;
  let cachedRollFn = null;

  function clamp(val, min, max) {
    return Math.max(min, Math.min(max, val));
  }

  async function loadRollFn() {
    if (cachedRollFn) return cachedRollFn;
    try {
      const mod = await import("./volley_20x6.js");
      if (typeof mod.rollTwentyBySix === "function") {
        cachedRollFn = mod.rollTwentyBySix;
        return cachedRollFn;
      }
    } catch (_err) {
      // Fallback to local PRNG if module import is blocked.
    }
    cachedRollFn = ({ seed = Date.now(), rollUuid, triadAnchor = 0 } = {}) => {
      let s = (Number(seed) >>> 0) || 1;
      const next = () => {
        s = (Math.imul(1664525, s) + 1013904223) >>> 0;
        return s / 0x100000000;
      };
      const frames = Array.from({ length: 20 }, (_, i) => ({
        roll: i + 1,
        d20: Math.floor(next() * 20) + 1,
        tens: "00",
        isInfinity: false,
        teal: Math.floor(next() * 6) + 1,
        violet: Math.floor(next() * 6) + 1,
        audioPad: Math.floor(next() * 30) + 1,
        karmaDelta: Math.floor(next() * 7) - 3
      }));
      const netKarma = frames.reduce((acc, f) => acc + f.karmaDelta, 0);
      const attackScore = frames.reduce((acc, f) => acc + f.teal + (f.d20 >= 15 ? 2 : 0), 0);
      const corruptionScore = frames.reduce((acc, f) => acc + f.violet, 0);
      return {
        roll_uuid: rollUuid || `v20x6-${seed}`,
        vanity: "100",
        seed,
        frames,
        verdict: {
          label: String(frames[0].audioPad),
          attackScore,
          corruptionScore,
          netKarma,
          infinityCount: 0,
          godModeUnlocked: triadAnchor >= 3,
          godModeTurns: 0,
          leadAudioPad: frames[0].audioPad
        }
      };
    };
    return cachedRollFn;
  }

  window.WolfVolleyGuard = Object.freeze({
    async roll(context = "bank-shot", opts = {}) {
      const now = Date.now();
      if (now - lastRollAt < COOLDOWN_MS) {
        return { ok: false, reason: "cooldown", context, delta: 0, verdict: null };
      }
      lastRollAt = now;

      const seed = Number(opts.seed ?? Date.now());
      const triadAnchor = clamp(Number(opts.triadAnchor ?? 0) || 0, 0, 9);
      const rollFn = await loadRollFn();
      const envelope = rollFn({ seed, rollUuid: opts.rollUuid, triadAnchor });
      const verdict = envelope?.verdict || {};

      const netKarma = Number(verdict.netKarma ?? 0);
      const corruptionScore = Number(verdict.corruptionScore ?? 0);
      const attackScore = Number(verdict.attackScore ?? 0);
      const delta = clamp(netKarma * 0.01, -0.35, 0.35);
      const mistake = corruptionScore > attackScore + 35 && !verdict.godModeUnlocked;

      return {
        ok: true,
        context,
        seed,
        roll_uuid: envelope.roll_uuid,
        delta: Number(delta.toFixed(3)),
        mistake,
        fallback: mistake ? "soft-recover" : "apply",
        verdict
      };
    }
  });
})();
