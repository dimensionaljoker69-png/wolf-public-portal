// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
(function (global) {
  "use strict";

  // === 13-BUTTON CHEAT CODES (ACTIVE DURING TOASTY OR LIVE PLAY) ===
  const CHEAT_CODES_13 = {
    echo_trail: {
      label: "Echo Trail (Cosmetic Aura + Faster Dash)",
      perk: "perk_echo_trail",
      toastyId: "echo_wolf",
      keys: [
        "ArrowUp","ArrowUp","ArrowDown","ArrowDown",
        "ArrowLeft","ArrowRight","ArrowLeft","ArrowRight",
        "b","a","b","a","Enter"
      ]
    },
    shadow_breaker: {
      label: "Shadow Breaker (Wider Swirl Radius +35%)",
      perk: "perk_shadow_breaker",
      toastyId: "shadow_rift",
      keys: [
        "ArrowLeft","ArrowRight","ArrowLeft","ArrowRight",
        "ArrowUp","ArrowUp","ArrowDown","ArrowDown",
        "x","y","x","y","Enter"
      ]
    },
    lucky_spiral: {
      label: "Lucky Spiral (Bonus Dice Reroll Token)",
      perk: "perk_lucky_spiral",
      toastyId: "spiral_eye",
      keys: [
        "ArrowUp","ArrowRight","ArrowDown","ArrowLeft",
        "ArrowUp","ArrowRight","ArrowDown","ArrowLeft",
        "a","a","b","b","Enter"
      ]
    },
    unlisted_69: {
      label: "Chapter 69 Fourth-Dimensional Block Break",
      perk: "perk_chapter_69",
      toastyId: "joker_glitch",
      keys: [
        "ArrowUp","ArrowDown","ArrowUp","ArrowDown",
        "ArrowLeft","ArrowLeft","ArrowRight","ArrowRight",
        "b","a","b","a","Enter"
      ]
    }
  };

  // Gamepad button index -> canonical token (standard W3C mapping)
  const PAD_TO_KEY = {
    12: "ArrowUp",
    13: "ArrowDown",
    14: "ArrowLeft",
    15: "ArrowRight",
    0: "a",    // A / Cross
    1: "b",    // B / Circle
    2: "x",    // X / Square
    3: "y",    // Y / Triangle
    9: "Enter" // Start / Options
  };

  // === SHADOW SWARM + SWIRL ATTACK ENGINE ===
  class ShadowSwarmEngine {
    constructor(opts) {
      this.bounds = (opts && opts.bounds) || { w: 800, h: 600 };
      this.shadows = [];
      this.player = { x: this.bounds.w / 2, y: this.bounds.h / 2, radius: 16, invulnMs: 0 };
      this.swirlCooldownMs = 0;
      this.swirlActiveMs = 0;
      this.spawnTimerMs = 0;
      this.onUnlock = (opts && opts.onUnlock) || function () {};
      this.onSwirl = (opts && opts.onSwirl) || function () {};
    }

    spawnWave(count) {
      const n = Math.max(1, Math.min(24, count || 6));
      for (let i = 0; i < n; i++) {
        const angle = (Math.PI * 2 * i) / n + Math.random() * 0.4;
        const dist = 220 + Math.random() * 140;
        this.shadows.push({
          id: "shd_" + Date.now() + "_" + i,
          x: this.player.x + Math.cos(angle) * dist,
          y: this.player.y + Math.sin(angle) * dist,
          vx: 0,
          vy: 0,
          hp: 1,
          speed: 55 + Math.random() * 45,
          radius: 10
        });
      }
    }

    triggerSwirlAttack() {
      if (this.swirlCooldownMs > 0) return false;
      const hasBreaker = localStorage.getItem("perk_shadow_breaker") === "1";
      const radius = hasBreaker ? 165 : 122;
      const knockback = hasBreaker ? 380 : 290;

      this.swirlActiveMs = 360;
      this.swirlCooldownMs = 1100;
      this.player.invulnMs = 450;

      let cleared = 0;
      this.shadows = this.shadows.filter((s) => {
        const dx = s.x - this.player.x;
        const dy = s.y - this.player.y;
        const dist = Math.hypot(dx, dy) || 1;
        if (dist <= radius) {
          s.vx = (dx / dist) * knockback;
          s.vy = (dy / dist) * knockback;
          s.hp -= 1;
          cleared++;
          return s.hp > 0;
        }
        return true;
      });

      this.onSwirl({ radius, cleared });
      return true;
    }

    step(dtMs, moveX, moveY) {
      const dt = Math.min(0.05, Math.max(0.001, dtMs / 1000));
      const dashBonus = localStorage.getItem("perk_echo_trail") === "1" ? 1.2 : 1.0;
      const moveSpeed = 190 * dashBonus;

      this.player.x += moveX * moveSpeed * dt;
      this.player.y += moveY * moveSpeed * dt;
      if (this.player.invulnMs > 0) this.player.invulnMs -= dtMs;
      if (this.swirlCooldownMs > 0) this.swirlCooldownMs -= dtMs;
      if (this.swirlActiveMs > 0) this.swirlActiveMs -= dtMs;

      this.spawnTimerMs += dtMs;
      if (this.spawnTimerMs >= 14000 && this.shadows.length < 18) {
        this.spawnTimerMs = 0;
        this.spawnWave(5);
      }

      for (const s of this.shadows) {
        const dx = this.player.x - s.x;
        const dy = this.player.y - s.y;
        const dist = Math.hypot(dx, dy) || 1;
        s.x += (dx / dist) * s.speed * dt + s.vx * dt;
        s.y += (dy / dist) * s.speed * dt + s.vy * dt;
        s.vx *= 0.88;
        s.vy *= 0.88;
      }
    }
  }

  // === STREET FIGHTER–STYLE COMBO GATE (ANTI-BRUTE-FORCE) ===
  const COMBO_MOVES = {
    swirl_breakout: {
      label: "Swirl Breakout (Escape Swarm)",
      seq: ["ArrowDown", "ArrowRight", "ArrowDown", "ArrowRight", "x"],
      maxGapMs: 420,
      maxTotalMs: 1800
    },
    aegis_guard: {
      label: "Aegis Guard (Defend / Parry)",
      seq: ["ArrowLeft", "ArrowDown", "ArrowRight", "b"],
      maxGapMs: 400,
      maxTotalMs: 1600
    },
    rift_counter: {
      label: "Rift Counter (Heavy Launch)",
      seq: ["ArrowRight", "ArrowDown", "ArrowRight", "y"],
      maxGapMs: 380,
      maxTotalMs: 1500
    }
  };

  class ComboGate {
    constructor(onExecute, onLockout) {
      this.onExecute = onExecute || function () {};
      this.onLockout = onLockout || function () {};
      this.buf = [];
      this.lastTs = 0;
      this.startTs = 0;
      this.misses = 0;
      this.lockoutUntil = 0;
    }

    feed(tok, now) {
      const t = now || performance.now();
      if (t < this.lockoutUntil) return null;

      if (this.buf.length && (t - this.lastTs) > 450) {
        this.buf = [];
      }
      if (!this.buf.length) this.startTs = t;
      this.lastTs = t;
      this.buf.push(tok);

      let anyPrefix = false;
      for (const [id, m] of Object.entries(COMBO_MOVES)) {
        const isPrefix = this.buf.every((k, i) => m.seq[i] === k);
        if (!isPrefix) continue;
        anyPrefix = true;

        if (this.buf.length === m.seq.length) {
          const total = t - this.startTs;
          this.buf = [];
          this.misses = 0;
          if (total <= m.maxTotalMs) {
            this.onExecute(id, m);
            return id;
          }
        }
      }

      if (!anyPrefix) {
        this.buf = [];
        this.misses += 1;
        // Anti-brute-force: 3 wrong/mashing inputs triggers a 1.2s lockout
        if (this.misses >= 3) {
          this.misses = 0;
          this.lockoutUntil = t + 1200;
          this.onLockout(1200);
        }
      }
      return null;
    }
  }

  // === INPUT BUFFER + TOASTY + BLUETOOTH GAMEPAD CONTROLLER ===
  const WolfArcade = {
    codes: CHEAT_CODES_13,
    buffer: [],
    activeToasty: null,
    toastyTimer: null,
    swarm: new ShadowSwarmEngine(),
    combos: new ComboGate(
      (id, move) => {
        if (id === "swirl_breakout") WolfArcade.swarm.triggerSwirlAttack();
        if (id === "aegis_guard") WolfArcade.swarm.player.invulnMs = Math.max(WolfArcade.swarm.player.invulnMs, 900);
        window.dispatchEvent(new CustomEvent("wolf:combo-hit", { detail: { id, label: move.label } }));
      },
      (ms) => {
        window.dispatchEvent(new CustomEvent("wolf:combo-lockout", { detail: { ms } }));
      }
    ),
    prevButtons: {},
    connectedPadName: null,

    pushToken(tok) {
      const norm = tok.length === 1 ? tok.toLowerCase() : tok;
      this.combos.feed(norm);
      this.buffer.push(norm);
      if (this.buffer.length > 13) this.buffer.shift();

      for (const [id, cfg] of Object.entries(CHEAT_CODES_13)) {
        if (this.activeToasty && cfg.toastyId !== this.activeToasty) continue;
        if (this.buffer.length === 13 && cfg.keys.every((k, i) => k === this.buffer[i])) {
          localStorage.setItem(cfg.perk, "1");
          this.buffer = [];
          this.clearToasty();
          console.log("[WOLF ARCADE UNLOCK]", id, cfg.label);
          if (id === "unlisted_69") {
            window.dispatchEvent(new CustomEvent("wolf:chapter69", { detail: cfg }));
          }
          window.dispatchEvent(new CustomEvent("wolf:cheat-unlocked", { detail: { id, ...cfg } }));
          return id;
        }
      }
      return null;
    },

    triggerToasty(toastyId, durationMs) {
      this.activeToasty = toastyId;
      this.buffer = [];
      clearTimeout(this.toastyTimer);
      window.dispatchEvent(new CustomEvent("wolf:toasty-show", { detail: { toastyId } }));
      this.toastyTimer = setTimeout(() => this.clearToasty(), durationMs || 6500);
    },

    clearToasty() {
      this.activeToasty = null;
      clearTimeout(this.toastyTimer);
      window.dispatchEvent(new CustomEvent("wolf:toasty-hide"));
    },

    pollGamepad() {
      if (!navigator.getGamepads) return { mx: 0, my: 0 };
      const pads = navigator.getGamepads();
      let mx = 0;
      let my = 0;
      for (const pad of pads) {
        if (!pad) continue;
        this.connectedPadName = pad.id;
        const ax = pad.axes[0] || 0;
        const ay = pad.axes[1] || 0;
        if (Math.abs(ax) > 0.18) mx = ax;
        if (Math.abs(ay) > 0.18) my = ay;

        for (let i = 0; i < pad.buttons.length; i++) {
          const pressed = !!pad.buttons[i].pressed;
          const was = !!this.prevButtons[pad.index + ":" + i];
          if (pressed && !was && PAD_TO_KEY[i]) {
            this.pushToken(PAD_TO_KEY[i]);
          }
          this.prevButtons[pad.index + ":" + i] = pressed;
        }
        break;
      }
      return { mx, my };
    }
  };

  window.addEventListener("keydown", (e) => {
    WolfArcade.pushToken(e.key);
  });

  window.addEventListener("gamepadconnected", (e) => {
    WolfArcade.connectedPadName = e.gamepad.id;
    console.log("[WOLF GAMEPAD CONNECTED]", e.gamepad.id);
  });

  global.WolfArcade = WolfArcade;
})(window);
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
