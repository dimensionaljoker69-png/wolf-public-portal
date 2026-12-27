// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
const PAL = {
  bg: "#080b0e",
  felt: "#2f6f52",
  mint: "#479c74",
  slate: "#4a6f8a",
  red: "#8c1d24",
  gold: "#b59038",
};

const STICKERS_36 = [
  {
    id: "wu_crest_01",
    ch: 1,
    tag: "36 CHAMBERS",
    sub: "ENTER THE HALL",
    fg: PAL.gold,
    trim: PAL.red,
  },
  {
    id: "chessboxin_09",
    ch: 9,
    tag: "CHESSBOXIN'",
    sub: "SWORDS & D20",
    fg: PAL.gold,
    trim: PAL.slate,
  },
  {
    id: "protect_rail_18",
    ch: 18,
    tag: "PROTECT YA RAIL",
    sub: "GUARD THE GATE",
    fg: PAL.red,
    trim: PAL.gold,
  },
  {
    id: "cream_rack_27",
    ch: 27,
    tag: "C.R.E.A.M.",
    sub: "QUARTERS ON RAIL",
    fg: PAL.mint,
    trim: PAL.gold,
  },
  {
    id: "shaolin_apex_36",
    ch: 36,
    tag: "SHAOLIN APEX",
    sub: "INFINITY 00 CROWN",
    fg: PAL.gold,
    trim: PAL.red,
  },
];

function drawWing(ctx, cx, cy, r, col) {
  ctx.fillStyle = col;
  ctx.beginPath();
  ctx.moveTo(cx - r * 0.85, cy - r * 0.35);
  ctx.lineTo(cx - r * 0.45, cy + r * 0.55);
  ctx.lineTo(cx, cy - r * 0.05);
  ctx.lineTo(cx + r * 0.45, cy + r * 0.55);
  ctx.lineTo(cx + r * 0.85, cy - r * 0.35);
  ctx.lineTo(cx + r * 0.55, cy - r * 0.35);
  ctx.lineTo(cx + r * 0.32, cy + r * 0.18);
  ctx.lineTo(cx, cy - r * 0.32);
  ctx.lineTo(cx - r * 0.32, cy + r * 0.18);
  ctx.lineTo(cx - r * 0.55, cy - r * 0.35);
  ctx.closePath();
  ctx.fill();
}

function renderSticker(spec, size = 256) {
  const c = document.createElement("canvas");
  c.width = size;
  c.height = size;
  const ctx = c.getContext("2d");
  const m = size * 0.5;
  ctx.fillStyle = PAL.bg;
  ctx.beginPath();
  ctx.arc(m, m, m * 0.92, 0, Math.PI * 2);
  ctx.fill();
  ctx.lineWidth = Math.max(4, size * 0.03);
  ctx.strokeStyle = spec.trim;
  ctx.stroke();
  drawWing(
    ctx, m, m * 0.86, m * 0.62, spec.fg
  );
  ctx.fillStyle = spec.fg;
  ctx.textAlign = "center";
  const f1 = Math.round(size * 0.09);
  ctx.font = `bold ${f1}px monospace`;
  ctx.fillText(spec.tag, m, m * 1.48);
  ctx.fillStyle = PAL.slate;
  const f2 = Math.round(size * 0.055);
  ctx.font = `${f2}px monospace`;
  ctx.fillText(spec.sub, m, m * 1.66);
  return c;
}

function slapSticker(surfaceId, stickerId) {
  const key = "wolf_citadel_stickers_v1";
  const raw = localStorage.getItem(key);
  const map = raw ? JSON.parse(raw) : {};
  map[surfaceId] = stickerId;
  const out = JSON.stringify(map);
  localStorage.setItem(key, out);
  return map;
}

window.WolfStickers36 = {
  PAL,
  STICKERS_36,
  renderSticker,
  slapSticker,
};
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎

/* WOLF_AI_SPEED_FACTOR */
window.__WOLF_GRID_SPEED = Object.assign({playerMultiplier:1.0,aiMultiplier:1.12,bucketPrefix:'vfn_grid_'}, window.__WOLF_GRID_SPEED || {});
