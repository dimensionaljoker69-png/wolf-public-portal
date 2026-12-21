// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
(function () {
  const SIG = '🌀🧬🙃☯️🫠🧬🌀#I8A🍎';
  const CHIME_TAG = '$Dimensional-Joker';
  const CHIME_PAY_URL = 'https://chime.com/pay/%24Dimensional-Joker';
  const QR_SRC = '/assets/chime-qr-dimensional-joker.png';

  function copyText(text, btn, resetLabel) {
    const done = () => {
      btn.textContent = 'Copied ' + text;
      setTimeout(() => { btn.textContent = resetLabel; }, 2200);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
    } else {
      fallbackCopy(text, done);
    }
  }

  function fallbackCopy(text, done) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); done(); } catch {}
    document.body.removeChild(ta);
  }

  function renderChimeWidget(mount) {
    if (!mount || mount.dataset.wolfChimeMounted === '1') return;
    mount.dataset.wolfChimeMounted = '1';
    mount.innerHTML = `
      <details class="wolf-chime-details"><summary class="wolf-chime-summary">Chime Pay (${CHIME_TAG})</summary>
      <div class="wolf-chime-box" data-wolf-sig="${SIG}">
        <div class="wolf-chime-kicker">Universal Scan-to-Pay Rail</div>
        <h3 class="wolf-chime-title">Scan or Tap to Pay &ndash; Chime (${CHIME_TAG})</h3>
        <p class="wolf-chime-sub">Anandaji Shaffer &bull; ChimeSign: <strong>${CHIME_TAG}</strong></p>
        <a href="${CHIME_PAY_URL}" target="_blank" rel="noopener noreferrer" title="Tap to open Chime (${CHIME_TAG})">
          <img class="wolf-chime-qr" src="${QR_SRC}" alt="Chime QR Code for ${CHIME_TAG}" loading="lazy" />
        </a>
        <div class="wolf-chime-actions">
          <button type="button" class="wolf-chime-btn" data-copy="${CHIME_TAG}">Copy ${CHIME_TAG}</button>
          <a class="wolf-chime-btn wolf-chime-btn-alt" href="${CHIME_PAY_URL}" target="_blank" rel="noopener noreferrer">Open Chime</a>
          <a class="wolf-chime-btn wolf-chime-btn-alt" href="${QR_SRC}" download="chime-qr-dimensional-joker.png">Save QR PNG</a>
        </div>
        <div class="wolf-chime-memo-row">
          <button type="button" class="wolf-chime-chip" data-copy="DONATE-WOLF">Copy DONATE-WOLF</button>
          <button type="button" class="wolf-chime-chip" data-copy="QUOTE-">Copy QUOTE- prefix</button>
          <button type="button" class="wolf-chime-chip" data-copy="BOL-">Copy BOL- prefix</button>
        </div>
        <div class="wolf-chime-rules">
          <strong>Include in Chime Note / Memo:</strong><br/>
          &bull; Donations / Supporters: <code>DONATE-WOLF</code><br/>
          &bull; Business Quotes &amp; Invoices: <code>QUOTE-####</code> or <code>BOL-####</code><br/>
          &bull; Artists &amp; Crew: 100% direct earnings pass-through; corporate &amp; donation net flows follow the 50% / 35% / 15% ledger.
        </div>
      </div>
      </details>
    `;
    mount.querySelectorAll('[data-copy]').forEach((btn) => {
      const label = btn.textContent;
      btn.addEventListener('click', () => copyText(btn.getAttribute('data-copy'), btn, label));
    });
  }

  function boot() {
    document.querySelectorAll('#wolf-chime-pay-mount, [data-wolf-chime-pay]').forEach(renderChimeWidget);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
