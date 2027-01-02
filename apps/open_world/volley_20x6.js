// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
export function rollTwentyBySix({ seed = Date.now(), rollUuid, triadAnchor = 0 } = {}) {
  let s = (seed >>> 0) || 1;
  const next = () => {
    s = (Math.imul(1664525, s) + 1013904223) >>> 0;
    return s / 0x100000000;
  };

  const frames = Array.from({ length: 20 }, (_, i) => {
    const d20 = Math.floor(next() * 20) + 1;
    const tensRaw = Math.floor(next() * 10) * 10;
    const isInfinity = tensRaw === 0 && next() < 0.12;
    const teal = Math.floor(next() * 6) + 1;
    const violet = Math.floor(next() * 6) + 1;
    const audioPad = Math.floor(next() * 30) + 1;
    const karmaDelta = Math.floor(next() * 7) - 3;
    return {
      roll: i + 1,
      d20,
      tens: isInfinity ? "00" : tensRaw,
      isInfinity,
      teal,
      violet,
      audioPad,
      karmaDelta,
    };
  });

  const infinityCount = frames.filter((f) => f.isInfinity).length;
  const netKarma = frames.reduce((acc, f) => acc + f.karmaDelta, 0);
  const attackScore = frames.reduce((acc, f) => acc + f.teal + (f.d20 >= 15 ? 2 : 0), 0);
  const corruptionScore = frames.reduce((acc, f) => acc + f.violet, 0);
  const godModeUnlocked = infinityCount >= 1 && triadAnchor >= 3;

  return {
    roll_uuid: rollUuid || `v20x6-${seed}`,
    vanity: "100",
    seed,
    frames,
    verdict: {
      label: godModeUnlocked ? "100" : String(frames[0].audioPad),
      attackScore,
      corruptionScore,
      netKarma,
      infinityCount,
      godModeUnlocked,
      godModeTurns: godModeUnlocked ? 3 : 0,
      leadAudioPad: frames[0].audioPad,
    },
  };
}

export function applyVolleyToGame({ game, volley, physics }) {
  const { verdict, roll_uuid, vanity = "100" } = volley;
  if (game === "pool" && physics?.nudgeBalls) {
    physics.nudgeBalls({
      roll_uuid,
      spread: Math.min(0.18, verdict.corruptionScore / 600),
      spinBias: (verdict.attackScore % 11) - 5,
      pocketShift: verdict.infinityCount > 0,
    });
  }
  return {
    roll_uuid,
    vanity,
    badge: verdict.label,
    karmaDelta: verdict.netKarma,
    audioPad: verdict.leadAudioPad,
  };
}

export function buildVolleyEnvelope({ game, volley, canonRef = "docs/dimensional_buzz_notes.md", physics }) {
  const applied = applyVolleyToGame({ game, volley, physics });
  return {
    schema: "wolf.volley.100.v1",
    game,
    canonRef,
    roll_uuid: volley.roll_uuid,
    vanity: volley.vanity || "100",
    seed: volley.seed,
    verdict: volley.verdict,
    applied,
  };
}

// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
