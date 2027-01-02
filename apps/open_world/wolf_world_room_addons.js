(() => {
  "use strict";
  const STICKER_KEY = "wolf_citadel_stickers_v1";
  const CHAMBER_KEY = "wolf_citadel_chambers_v1";
  const BALL_KEY = "wolf_citadel_pool_balls_v1";
  const CUE_KEY = "wolf_citadel_pool_cues_v1";

  function loadJson(key, fallback) {
    try {
      const raw = window.localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (_err) {
      return fallback;
    }
  }

  function saveJson(key, value) {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch (_err) {
      // Ignore storage quota/private mode errors.
    }
  }

  const WolfWorldAddons = {
    setBallSet(ballSetId = "standard") {
      const clean = String(ballSetId || "standard").trim() || "standard";
      saveJson(BALL_KEY, { id: clean, updatedAt: Date.now() });
      return clean;
    },
    setCueStick(cueId = "standard") {
      const clean = String(cueId || "standard").trim() || "standard";
      saveJson(CUE_KEY, { id: clean, updatedAt: Date.now() });
      return clean;
    },
    getState() {
      return {
        chambers: loadJson(CHAMBER_KEY, { unlocked: 1, total: 36, clearedIds: [] }),
        stickers: loadJson(STICKER_KEY, []),
        skinId: window.WolfSkinPicker?.currentSkinId || "default",
        ballSet: loadJson(BALL_KEY, { id: "standard" }).id,
        cueId: loadJson(CUE_KEY, { id: "standard" }).id
      };
    },
    unlockChamber(chamberNum) {
      const state = this.getState().chambers;
      const clamped = Math.max(1, Math.min(36, Number(chamberNum) || 1));
      if (!state.clearedIds.includes(clamped)) state.clearedIds.push(clamped);
      state.unlocked = Math.max(state.unlocked, Math.min(36, clamped + 1));
      saveJson(CHAMBER_KEY, state);
      return state;
    },
    addSticker(sticker) {
      if (!sticker || !sticker.id) return this.getState().stickers;
      const list = this.getState().stickers;
      list.push({
        id: String(sticker.id),
        label: String(sticker.label || "Emblem"),
        target: String(sticker.target || "pool-rail"),
        x: Number(sticker.x ?? 0.5),
        y: Number(sticker.y ?? 0.5),
        scale: Number(sticker.scale ?? 1),
        rot: Number(sticker.rot ?? 0)
      });
      saveJson(STICKER_KEY, list);
      return list;
    },
    renderPoolHall(state, save, mBody) {
      const chambers = this.getState().chambers;
      const stickers = this.getState().stickers;
      const volleyReady = typeof window.WolfVolley20x6 === "object";
      mBody.innerHTML =
        `<p style="margin-bottom:8px;"><strong>POOL HALL // 36 CHAMBERS</strong> — Chamber ${chambers.unlocked}/36</p>` +
        `<p style="margin-bottom:10px;color:#cbd5e1;">Surface skin: <span id="pool-skin-label">default</span> · Stickers placed: ${stickers.length} · 20x6 Volley: ${volleyReady ? "READY" : "STANDBY"}</p>` +
        `<div style="display:flex;gap:8px;flex-wrap:wrap;">` +
        `<button type="button" id="pool-clear-chamber" class="hud-btn">Clear Chamber +1</button>` +
        `<button type="button" id="pool-add-sticker" class="hud-btn">Place Rail Sticker</button>` +
        `</div>`;
      const clearBtn = mBody.querySelector("#pool-clear-chamber");
      const stickerBtn = mBody.querySelector("#pool-add-sticker");
      if (clearBtn) {
        clearBtn.addEventListener("click", () => {
          this.unlockChamber(chambers.unlocked);
          if (typeof save === "function") save(state);
          this.renderPoolHall(state, save, mBody);
        });
      }
      if (stickerBtn) {
        stickerBtn.addEventListener("click", () => {
          this.addSticker({ id: `stk_${Date.now()}`, label: "Chamber Sigil", target: "pool-rail", x: 0.25, y: 0.5 });
          this.renderPoolHall(state, save, mBody);
        });
      }
    }
  };

  window.WolfWorldAddons = WolfWorldAddons;
})();
