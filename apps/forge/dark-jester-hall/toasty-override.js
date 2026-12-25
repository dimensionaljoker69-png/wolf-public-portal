// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
const T_PAL = {
  bg: "#080b0e",
  felt: "#2f6f52",
  slate: "#4a6f8a",
  red: "#8c1d24",
  gold: "#b59038",
};

let activeOverride = null;
let overrideTimer = null;
let cardEl = null;

function playToastyChirp(isOverride) {
  const AC =
    window.AudioContext ||
    window.webkitAudioContext;
  if (!AC) return;
  try {
    const ctx = new AC();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(
      432, ctx.currentTime
    );
    osc.frequency.exponentialRampToValueAtTime(
      isOverride ? 864 : 648,
      ctx.currentTime + 0.14
    );
    gain.gain.setValueAtTime(
      0.08, ctx.currentTime
    );
    gain.gain.exponentialRampToValueAtTime(
      0.001, ctx.currentTime + 0.18
    );
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.19);
  } catch (_) {}
}

function ensureCard() {
  if (cardEl) return cardEl;
  const el = document.createElement("div");
  el.id = "wolf-toasty-card";
  Object.assign(el.style, {
    position: "fixed",
    right: "14px",
    bottom: "16px",
    zIndex: "99999",
    maxWidth: "280px",
    padding: "10px 14px",
    background: T_PAL.bg,
    color: T_PAL.gold,
    border: `2px solid ${T_PAL.red}`,
    borderRadius: "6px",
    fontFamily: "monospace",
    fontSize: "12px",
    boxShadow: "0 6px 18px #000000cc",
    transform: "translateX(130%)",
    transition: "transform 0.22s ease",
    cursor: "pointer",
    userSelect: "none",
  });
  el.addEventListener("click", (e) => {
    if (!activeOverride) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    executeOverride();
  });
  document.body.appendChild(el);
  cardEl = el;
  return el;
}

function dismissToasty() {
  if (overrideTimer) {
    clearTimeout(overrideTimer);
    overrideTimer = null;
  }
  activeOverride = null;
  if (cardEl) {
    cardEl.style.transform =
      "translateX(130%)";
  }
}

function executeOverride() {
  if (!activeOverride) return;
  const item = activeOverride;
  dismissToasty();
  if (typeof item.onAction === "function") {
    item.onAction(item);
  }
  const ev = new CustomEvent(
    "wolf:toasty-action",
    { detail: item }
  );
  window.dispatchEvent(ev);
}

function triggerToasty(opts) {
  const cfg = Object.assign(
    {
      title: "TOASTY!",
      msg: "CHAMBER BONUS READY",
      actionLabel: "",
      durationMs: 4200,
      onAction: null,
    },
    opts || {}
  );
  if (
    window.WolfToastCards &&
    typeof window.WolfToastCards.push ===
      "function"
  ) {
    window.WolfToastCards.push(cfg);
  }
  const el = ensureCard();
  const hasAct = Boolean(
    cfg.actionLabel || cfg.onAction
  );
  el.style.borderColor = hasAct
    ? T_PAL.gold
    : T_PAL.red;
  el.innerHTML =
    `<div style="font-weight:bold;` +
    `color:${T_PAL.gold}">` +
    `${cfg.title}</div>` +
    `<div style="color:${T_PAL.slate};` +
    `margin-top:3px">${cfg.msg}</div>` +
    (hasAct
      ? `<div style="margin-top:6px;` +
        `padding:3px 6px;` +
        `background:${T_PAL.red};` +
        `color:#fff;font-weight:bold;` +
        `text-align:center">` +
        `${cfg.actionLabel || "ACT NOW"}` +
        `</div>`
      : "");
  if (overrideTimer) {
    clearTimeout(overrideTimer);
  }
  activeOverride = hasAct ? cfg : null;
  requestAnimationFrame(() => {
    el.style.transform = "translateX(0)";
  });
  playToastyChirp(hasAct);
  overrideTimer = setTimeout(
    dismissToasty,
    cfg.durationMs
  );
  return cfg;
}

window.addEventListener(
  "keydown",
  (e) => {
    if (!activeOverride) return;
    if (
      e.code === "Enter" ||
      e.code === "Space"
    ) {
      e.preventDefault();
      e.stopImmediatePropagation();
      executeOverride();
    } else if (e.code === "Escape") {
      dismissToasty();
    }
  },
  true
);

window.addEventListener(
  "wolf:cheat-unlocked",
  (e) => {
    const st = (e && e.detail) || {};
    triggerToasty({
      title: "TOASTY! 36-CHAMBER CODE",
      msg:
        `+${st.railQuarters || 4} ` +
        "QUARTERS ON RAIL | CH.00 OPEN",
      actionLabel: "ENTER CHAMBER 00",
    });
  }
);

window.WolfToasty = {
  triggerToasty,
  executeOverride,
  dismissToasty,
};
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎

/* WOLF_AI_SPEED_FACTOR */
window.__WOLF_GRID_SPEED = Object.assign({playerMultiplier:1.0,aiMultiplier:1.12,bucketPrefix:'vfn_grid_'}, window.__WOLF_GRID_SPEED || {});
