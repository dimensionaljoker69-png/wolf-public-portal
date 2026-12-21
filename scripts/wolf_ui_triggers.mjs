const MULTI_ATTACK_MODES = new Set(['CHAIN', 'SWEEP', 'TAG_SURGE']);

export function createWolfUiAdapter({ retroEngine = null, poolEngine = null, onLog = console.log } = {}) {
  function triggerCombatMode(mode, payload = {}) {
    if (!MULTI_ATTACK_MODES.has(mode)) {
      onLog(`[wolf-ui] BLOCKED combat mode: ${String(mode)}`);
      return { ok: false, reason: 'INVALID_MODE' };
    }
    if (retroEngine && typeof retroEngine.executeMode === 'function') {
      return { ok: true, mode, result: retroEngine.executeMode(mode, payload) };
    }
    if (retroEngine && typeof retroEngine.trigger === 'function') {
      return { ok: true, mode, result: retroEngine.trigger(mode, payload) };
    }
    onLog(`[wolf-ui] STUB combat mode: ${mode}`);
    return { ok: true, mode, stubbed: true };
  }

  function slapSticker(stickerId, selector = '[data-sticker-surface]') {
    if (!stickerId) {
      return { ok: false, reason: 'MISSING_STICKER_ID' };
    }
    if (poolEngine && typeof poolEngine.applyStickerToSurface === 'function') {
      return { ok: true, stickerId, selector, result: poolEngine.applyStickerToSurface(stickerId, selector) };
    }
    if (typeof document !== 'undefined') {
      const target = document.querySelector(selector);
      if (target) {
        target.dataset.lastSticker = stickerId;
        return { ok: true, stickerId, selector, domApplied: true };
      }
    }
    onLog(`[wolf-ui] STUB sticker: ${stickerId} -> ${selector}`);
    return { ok: true, stickerId, selector, stubbed: true };
  }

  function bindDomTriggers(root = typeof document !== 'undefined' ? document : null) {
    if (!root || typeof root.querySelectorAll !== 'function') return 0;
    let bound = 0;
    root.querySelectorAll('[data-combat-mode]').forEach((el) => {
      el.addEventListener('click', () => triggerCombatMode(el.dataset.combatMode));
      bound += 1;
    });
    root.querySelectorAll('[data-sticker-id]').forEach((el) => {
      el.addEventListener('click', () =>
        slapSticker(el.dataset.stickerId, el.dataset.stickerSurface || '[data-sticker-surface]')
      );
      bound += 1;
    });
    return bound;
  }

  return { triggerCombatMode, slapSticker, bindDomTriggers };
}
