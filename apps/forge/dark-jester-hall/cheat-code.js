// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
const SEQUENCES = [
  ["UP", "UP", "DOWN", "DOWN", "LEFT", "RIGHT", "LEFT", "RIGHT", "A", "B", "B", "A", "A"],
  ["UP", "UP", "DOWN", "DOWN", "LEFT", "RIGHT", "LEFT", "RIGHT", "A", "B", "B", "A", "START"],
];
const SEQ = SEQUENCES[0];

const KEY_MAP = {
  ArrowUp: "UP",
  KeyW: "UP",
  ArrowDown: "DOWN",
  KeyS: "DOWN",
  ArrowLeft: "LEFT",
  KeyA: "LEFT",
  ArrowRight: "RIGHT",
  KeyD: "RIGHT",
  KeyZ: "A",
  Space: "A",
  KeyX: "B",
  Backspace: "B",
  Enter: "START",
  ShiftLeft: "SELECT",
  ShiftRight: "SELECT",
};

const STORE_KEY = "wolf_citadel_cheat_v1";

function loadCheatState() {
  try {
    const raw = localStorage.getItem(STORE_KEY);
    if (raw) return JSON.parse(raw);
  } catch (_) {}
  return { unlocked: false, chamberZero: false, railQuarters: 0, count: 0, stickerId: "godfather_code_00" };
}

function saveCheatState(st) {
  localStorage.setItem(STORE_KEY, JSON.stringify(st));
  return st;
}

function triggerCheatUnlock(matchedSeq) {
  const st = loadCheatState();
  st.unlocked = true;
  st.chamberZero = true;
  st.railQuarters = 1;
  st.count += 1;
  st.sequenceLength = Array.isArray(matchedSeq) ? matchedSeq.length : 13;
  saveCheatState(st);
  if (window.WolfStickers36) {
    window.WolfStickers36.slapSticker("rail_corner_01", "godfather_code_00");
  }
  const ev = new CustomEvent("wolf:cheat-unlocked", { detail: st });
  window.dispatchEvent(ev);
  return st;
}

const maxLen = Math.max(...SEQUENCES.map((s) => s.length));
const buf = [];

function matchesTail(seq) {
  if (buf.length < seq.length) return false;
  const offset = buf.length - seq.length;
  for (let i = 0; i < seq.length; i++) {
    if (buf[offset + i] !== seq[i]) return false;
  }
  return true;
}

function pushInput(code) {
  if (!code) return null;
  buf.push(code);
  if (buf.length > maxLen) {
    buf.shift();
  }
  for (const seq of SEQUENCES) {
    if (matchesTail(seq)) {
      buf.length = 0;
      return triggerCheatUnlock(seq);
    }
  }
  return null;
}

function bindCheatInputs() {
  window.addEventListener("keydown", (e) => {
    const tag = (e.target && e.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA") return;
    const mapped = KEY_MAP[e.code];
    if (mapped) {
      pushInput(mapped);
    }
  });
  document.addEventListener("click", (e) => {
    const el = e.target.closest("[data-cheat-btn]");
    if (!el) return;
    const btn = el.getAttribute("data-cheat-btn");
    pushInput(btn);
  });
}

bindCheatInputs();

window.WolfCheatCode = {
  SEQ,
  SEQUENCES,
  loadCheatState,
  pushInput,
  triggerCheatUnlock,
};
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎

/* WOLF_AI_SPEED_FACTOR */
window.__WOLF_GRID_SPEED = Object.assign({playerMultiplier:1.0,aiMultiplier:1.12,bucketPrefix:'vfn_grid_'}, window.__WOLF_GRID_SPEED || {});
