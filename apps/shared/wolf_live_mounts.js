import { loadWolfResources } from './wolf_sheet_loader.js';
import { rollOptionalChessDice, FIB_GATES } from './wolf_fib_dice_bridge.js';

export async function mountWolfLiveSystems() {
  document.body.classList.add('wolf-has-dock', 'wolf-sky-inverted', 'wolf-sky-declutter');

  const manifest = await loadWolfResources();
  const countEls = document.querySelectorAll('[data-wolf-resource-count]');
  countEls.forEach((el) => {
    if (manifest.total > 0) el.textContent = `${manifest.total} synced resources`;
  });

  document.querySelectorAll('[data-candle-toggle], .candle-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const card = btn.closest('.memorial-card, .tribute-card, article, li') || btn.parentElement;
      if (card) card.classList.add('wolf-flame-active');
    }, { passive: true });
  });

  window.WOLF_LIVE_API = {
    FIB_GATES,
    manifest,
    rollChessDice: (fibIndex = 3, enabled = false) => rollOptionalChessDice(fibIndex, enabled),
  };
  return window.WOLF_LIVE_API;
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => { mountWolfLiveSystems().catch(() => {}); });
} else {
  mountWolfLiveSystems().catch(() => {});
}
