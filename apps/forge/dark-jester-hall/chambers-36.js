// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
const WINGS = [
  { id: 1, name: "CITADEL PRIME", a: 1, b: 9 },
  { id: 2, name: "IRON FORGE", a: 10, b: 18 },
  { id: 3, name: "AETHER SYNTH", a: 19, b: 27 },
  { id: 4, name: "VOID & APEX", a: 28, b: 36 },
];

const STATIONS = [
  "pool-8ball",
  "pool-9ball",
  "foosball-pit",
  "vector-cabinet",
  "dj-booth-432",
  "garage-bay",
  "sky-dome",
  "dice-chess-3d",
  "apex-vault",
];

const CHAMBERS_36 = Array.from(
  { length: 36 },
  (_, idx) => {
    const num = idx + 1;
    const wIdx = Math.floor(idx / 9);
    const wing = WINGS[wIdx];
    const st = STATIONS[idx % STATIONS.length];
    return {
      num,
      code: String(num).padStart(2, "0"),
      wingId: wing.id,
      wingName: wing.name,
      chapter: num,
      station: st,
      reqWins: idx * 2,
      cloth: "#2f6f52",
      rail: "#4a6f8a",
      trim: "#b59038",
      sticker: null,
    };
  }
);

const CH_STORE = "wolf_citadel_chambers_v1";

function loadChambers() {
  const raw = localStorage.getItem(CH_STORE);
  if (raw) {
    try {
      return JSON.parse(raw);
    } catch (_) {}
  }
  return {
    unlocked: [0, 1],
    active: 1,
    wins: 0,
    sponsoredQuarters: 2,
    backerTier: "DOOR_FREE",
    custom: {},
  };
}

function saveChambers(st) {
  localStorage.setItem(
    CH_STORE, JSON.stringify(st)
  );
  return st;
}

function recordWin(pts = 1) {
  const st = loadChambers();
  st.wins += pts;
  for (const ch of CHAMBERS_36) {
    if (
      st.wins >= ch.reqWins &&
      !st.unlocked.includes(ch.num)
    ) {
      st.unlocked.push(ch.num);
      if (window.WolfToasty) {
        window.WolfToasty.triggerToasty({
          title: `CHAMBER ${ch.code} OPEN`,
          msg: `${ch.wingName} | ${ch.station}`,
          actionLabel: `ENTER CH.${ch.code}`,
        });
      }
    }
  }
  return saveChambers(st);
}

window.WolfChambers36 = {
  WINGS,
  CHAMBERS_36,
  loadChambers,
  saveChambers,
  recordWin,
};
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎

/* WOLF_AI_SPEED_FACTOR */
window.__WOLF_GRID_SPEED = Object.assign({playerMultiplier:1.0,aiMultiplier:1.12,bucketPrefix:'vfn_grid_'}, window.__WOLF_GRID_SPEED || {});
