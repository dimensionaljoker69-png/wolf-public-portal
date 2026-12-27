// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
const ROSTER_KEY = "wolf_custom_fighters_v1";

const DEFAULT_ROSTER = [
  {
    id: "dimensional-joker",
    name: "Dimensional Joker",
    style: "Aries Rift Striker",
    powerName: "Rift Step",
    origin: "Ch.01 | West Georgia Gate",
    color: "#b59038",
    pow: 8, spd: 9, grd: 6, spr: 9,
    wins: 0, custom: false,
  },
  {
    id: "cerberus-warden",
    name: "Cerberus Warden",
    style: "Citadel Bastion",
    powerName: "Iron Aegis",
    origin: "Ch.09 | Node Alpha Core",
    color: "#4a6f8a",
    pow: 9, spd: 5, grd: 10, spr: 8,
    wins: 0, custom: false,
  },
  {
    id: "aries-vanguard",
    name: "Aries Vanguard",
    style: "Chaos Trickster",
    powerName: "Rail Slipstream",
    origin: "Ch.18 | Forge Underpass",
    color: "#8c1d24",
    pow: 7, spd: 10, grd: 6, spr: 9,
    wins: 0, custom: false,
  },
  {
    id: "virgo-sentinel",
    name: "Virgo Sentinel",
    style: "Sanctuary Guardian",
    powerName: "432Hz Pulse Shield",
    origin: "Ch.27 | Sky Sentinel Dome",
    color: "#479c74",
    pow: 7, spd: 7, grd: 9, spr: 9,
    wins: 0, custom: false,
  },
];

function loadRoster() {
  const raw = localStorage.getItem(ROSTER_KEY);
  if (raw) {
    try {
      const arr = JSON.parse(raw);
      if (Array.isArray(arr) && arr.length) {
        return arr.map((f) =>
          Object.assign(
            {
              powerName: "Kinetic Surge",
              origin: "Dreams of Chaos Canon",
              custom: false,
            },
            f
          )
        );
      }
    } catch (_) {}
  }
  return DEFAULT_ROSTER.map((f) => ({ ...f }));
}

function saveRoster(list) {
  const capped = list.slice(0, 36);
  localStorage.setItem(
    ROSTER_KEY, JSON.stringify(capped)
  );
  return capped;
}

function canForgeCustom() {
  if (!window.WolfChambers36) return false;
  const st =
    window.WolfChambers36.loadChambers();
  return (
    st.wins >= 4 || st.unlocked.length >= 4
  );
}

function forgeCustomCard(spec) {
  const list = loadRoster();
  const clamp = (v) =>
    Math.max(4, Math.min(12, Number(v) || 8));
  let pow = clamp(spec.pow);
  let spd = clamp(spec.spd);
  let grd = clamp(spec.grd);
  let spr = clamp(spec.spr);
  while (pow + spd + grd + spr > 32) {
    if (pow > 4) pow -= 1;
    else if (spd > 4) spd -= 1;
    else if (grd > 4) grd -= 1;
    else if (spr > 4) spr -= 1;
  }
  const cleanName = String(
    spec.name || "Initiate"
  ).slice(0, 28);
  const slug = cleanName
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-");
  const card = {
    id: `${slug}-${Date.now()}`,
    name: cleanName,
    style: String(
      spec.style || "Shadow Skater"
    ).slice(0, 28),
    powerName: String(
      spec.powerName || "Rail Spark"
    ).slice(0, 28),
    origin: String(
      spec.origin || "Side Story Entry"
    ).slice(0, 140),
    color: spec.color || "#b59038",
    pow, spd, grd, spr,
    wins: 0,
    custom: true,
  };
  list.push(card);
  saveRoster(list);
  if (window.WolfToasty) {
    window.WolfToasty.triggerToasty({
      title: "NEW LORE CARD FORGED",
      msg: `${card.name} | ${card.powerName}`,
      actionLabel: "VIEW ROSTER DECK",
    });
  }
  return card;
}

window.WolfRosterCards = {
  ROSTER_KEY,
  DEFAULT_ROSTER,
  loadRoster,
  saveRoster,
  canForgeCustom,
  forgeCustomCard,
};
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎

/* WOLF_AI_SPEED_FACTOR */
window.__WOLF_GRID_SPEED = Object.assign({playerMultiplier:1.0,aiMultiplier:1.12,bucketPrefix:'vfn_grid_'}, window.__WOLF_GRID_SPEED || {});
