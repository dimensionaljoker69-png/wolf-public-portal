(() => {
  const topBar = document.querySelector("#top-bar > div");
  const badge = document.createElement("span");
  badge.id = "hud-pad";
  badge.className = "pill";
  badge.style.color = "#94a3b8";
  badge.textContent = "PAD: READY";
  if (topBar) topBar.appendChild(badge);

  const prevBtn = {};
  const heldKeys = new Set();

  function setKey(code, down) {
    if (down && !heldKeys.has(code)) {
      heldKeys.add(code);
      window.dispatchEvent(new KeyboardEvent("keydown", { code, bubbles: true }));
    } else if (!down && heldKeys.has(code)) {
      heldKeys.delete(code);
      window.dispatchEvent(new KeyboardEvent("keyup", { code, bubbles: true }));
    }
  }

  function tapKey(code) {
    window.dispatchEvent(new KeyboardEvent("keydown", { code, bubbles: true }));
    setTimeout(() => window.dispatchEvent(new KeyboardEvent("keyup", { code, bubbles: true })), 40);
  }

  function clickFirst(selectors) {
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (el && !el.disabled) { el.click(); return true; }
    }
    return false;
  }

  function rumble(gp, ms, strength) {
    try {
      if (gp && gp.vibrationActuator && gp.vibrationActuator.playEffect) {
        gp.vibrationActuator.playEffect("dual-rumble", {
          startDelay: 0, duration: ms, weakMagnitude: strength * 0.6, strongMagnitude: strength
        });
      }
    } catch {}
  }

  function cycleRadio(dir) {
    const sel = document.getElementById("sel-radio-channel");
    if (!sel) return;
    sel.selectedIndex = (sel.selectedIndex + dir + sel.options.length) % sel.options.length;
    sel.dispatchEvent(new Event("change", { bubbles: true }));
  }

  window.addEventListener("gamepadconnected", (e) => {
    badge.style.color = "#34d399";
    badge.style.borderColor = "#34d399";
    badge.textContent = `PAD: ${e.gamepad.id.slice(0, 18).toUpperCase()}`;
  });
  window.addEventListener("gamepaddisconnected", () => {
    badge.style.color = "#94a3b8";
    badge.style.borderColor = "#334155";
    badge.textContent = "PAD: READY";
  });

  function poll() {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    const gp = Array.from(pads).find((p) => p && p.connected);
    if (gp) {
      if (badge.textContent === "PAD: READY") {
        badge.style.color = "#34d399";
        badge.style.borderColor = "#34d399";
        badge.textContent = `PAD: ${gp.id.slice(0, 18).toUpperCase()}`;
      }
      const ax = gp.axes[0] || 0, ay = gp.axes[1] || 0;
      const b = (i) => Boolean(gp.buttons[i] && gp.buttons[i].pressed);
      const edge = (i) => { const cur = b(i); const hit = cur && !prevBtn[i]; prevBtn[i] = cur; return hit; };

      setKey("KeyA", ax < -0.26 || b(14));
      setKey("KeyD", ax > 0.26 || b(15));
      setKey("KeyW", ay < -0.26 || b(12));
      setKey("KeyS", ay > 0.26 || b(13));

      if (edge(4)) { cycleRadio(-1); rumble(gp, 50, 0.2); }
      if (edge(5)) { cycleRadio(1); rumble(gp, 50, 0.2); }

      const modal = document.getElementById("modal-backdrop");
      const inModal = modal && modal.style.display === "block";

      if (inModal) {
        if (edge(0)) { clickFirst(["#fm-re", '[data-st="STRIKE"]', "#pk-deal", "#pk-call", "#b-clash", "#b-duel", "#b-dark"]); rumble(gp, 95, 0.4); }
        if (edge(1)) { if (!clickFirst(['[data-st="GUARD"]', "#pk-fold"])) clickFirst(["#btn-close-modal"]); rumble(gp, 70, 0.25); }
        if (edge(2)) { clickFirst(['[data-st="COUNTER"]', "#pk-raise"]); rumble(gp, 95, 0.35); }
        if (edge(3)) { clickFirst(["#fm-ro", '[data-st="SPIRIT"]', "#pk-allin"]); rumble(gp, 130, 0.5); }
        if (edge(9)) { clickFirst(["#btn-close-modal"]); }
      } else {
        if (edge(0)) { tapKey("KeyE"); rumble(gp, 90, 0.35); }
        if (edge(1) || edge(7)) { tapKey("ShiftLeft"); rumble(gp, 110, 0.45); }
        if (edge(2) || edge(8)) { tapKey("KeyV"); rumble(gp, 80, 0.25); }
        if (edge(3) || edge(9)) { tapKey("KeyP"); rumble(gp, 70, 0.2); }
        if (edge(6)) { tapKey("Space"); rumble(gp, 60, 0.2); }
      }
    }
    requestAnimationFrame(poll);
  }
  requestAnimationFrame(poll);
})();
