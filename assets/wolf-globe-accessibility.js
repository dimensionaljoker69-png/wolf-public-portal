/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
(() => {
  const DEFAULT_EVENTS = [
    { id: 'sanctuary', title: 'Priority One Sanctuary', lat: 33.85, lon: -84.77, summary: 'Human-loop help, ICE card, and offline life-safety directory.', route: '/sanctuary.html', priority: 'P1' },
    { id: 'swpc', title: 'NOAA SWPC / Solar Wind', lat: 40.0, lon: -105.2, summary: 'Public space-weather and geomagnetic watch telemetry.', route: '/apps/sky_sentinel/', priority: 'P2' },
    { id: 'polar', title: 'Polar & Cosmic Signal Feed', lat: 78.2, lon: 15.6, summary: 'Mathematical signal reconstruction and Schumann/particle logs.', route: '/apps/sky_sentinel/', priority: 'P2' }
  ];

  function injectStyles() {
    if (document.getElementById('wolf-globe-a11y-style')) return;
    const style = document.createElement('style');
    style.id = 'wolf-globe-a11y-style';
    style.textContent = [
      '.wolf-globe-wrap{background:#080b0e;color:#e6efe9;border:1px solid #2f6f52;border-radius:12px;padding:14px;margin:16px 0;font-family:system-ui,-apple-system,sans-serif}',
      '.wolf-globe-top{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-bottom:10px}',
      '.wolf-globe-ice{background:#8c1d24;color:#fff;border:1px solid #d96b72;border-radius:8px;padding:10px 14px;min-height:44px;font-weight:700;text-decoration:none;display:inline-flex;align-items:center}',
      '.wolf-globe-controls{display:flex;gap:6px;flex-wrap:wrap}',
      '.wolf-globe-btn{background:#121920;color:#e6efe9;border:1px solid #4a6f8a;border-radius:8px;padding:10px 12px;min-height:44px;min-width:44px;font-size:15px;cursor:pointer}',
      '.wolf-globe-btn:focus-visible,.wolf-globe-ice:focus-visible,.wolf-marker:focus-visible{outline:3px solid #479c74;outline-offset:2px}',
      '.wolf-globe-stage{position:relative;width:100%;height:320px;border-radius:10px;overflow:hidden;border:1px solid #4a6f8a;background:radial-gradient(circle at 50% 45%,#13222b 0%,#080b0e 72%);touch-action:none;user-select:none}',
      '.wolf-globe-plane{position:absolute;inset:0;transform-origin:center center;will-change:transform}',
      '.wolf-globe-ring{position:absolute;left:50%;top:50%;width:240px;height:240px;margin:-120px 0 0 -120px;border-radius:50%;border:1px solid rgba(71,156,116,.35);box-shadow:inset 0 0 36px rgba(74,111,138,.25)}',
      '.wolf-marker{position:absolute;transform:translate(-50%,-50%);min-width:44px;min-height:44px;border-radius:999px;border:2px solid #479c74;background:#080b0e;color:#e6efe9;font-size:12px;font-weight:700;cursor:pointer;display:flex;align-items:center;justify-content:center}',
      '.wolf-marker[data-priority="P1"]{border-color:#d96b72;background:#2a1014}',
      '.wolf-marker[aria-selected="true"]{box-shadow:0 0 0 3px rgba(71,156,116,.55)}',
      '.wolf-info-card{margin-top:10px;padding:12px;border-radius:10px;border:1px solid #479c74;background:#0d1419;display:none}',
      '.wolf-info-card[data-open="true"]{display:block}',
      '.wolf-info-head{display:flex;justify-content:space-between;align-items:center;gap:8px}',
      '.wolf-info-title{margin:0;font-size:16px;color:#f3f8f5}',
      '.wolf-info-actions{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}',
      '.wolf-info-link{background:#2f6f52;color:#f4faf7;text-decoration:none;padding:10px 14px;border-radius:8px;min-height:44px;display:inline-flex;align-items:center;font-weight:600}'
    ].join('\n');
    document.head.appendChild(style);
  }

  function project(lat, lon) {
    const x = ((lon + 180) / 360) * 84 + 8;
    const y = ((90 - lat) / 180) * 76 + 12;
    return { x, y };
  }

  function initWolfGlobe(targetSelector, events = DEFAULT_EVENTS) {
    const host = document.querySelector(targetSelector);
    if (!host) return;
    injectStyles();

    let scale = 1;
    let panX = 0;
    let panY = 0;
    const pointers = new Map();
    let pinchStartDist = null;
    let pinchStartScale = 1;

    host.innerHTML = [
      '<div class="wolf-globe-wrap" role="region" aria-label="Interactive Event Globe">',
      '  <div class="wolf-globe-top">',
      '    <a class="wolf-globe-ice" href="/sanctuary.html">Need Help Now (P1)</a>',
      '    <div class="wolf-globe-controls">',
      '      <button type="button" class="wolf-globe-btn" data-act="zoom-in" aria-label="Zoom in">+</button>',
      '      <button type="button" class="wolf-globe-btn" data-act="zoom-out" aria-label="Zoom out">-</button>',
      '      <button type="button" class="wolf-globe-btn" data-act="reset" aria-label="Reset view">Reset</button>',
      '    </div>',
      '  </div>',
      '  <div class="wolf-globe-stage" tabindex="0" aria-label="Zoomable globe canvas. Use buttons, pinch, or drag.">',
      '    <div class="wolf-globe-plane">',
      '      <div class="wolf-globe-ring" aria-hidden="true"></div>',
      '    </div>',
      '  </div>',
      '  <div class="wolf-info-card" data-open="false" role="dialog" aria-live="polite">',
      '    <div class="wolf-info-head">',
      '      <h3 class="wolf-info-title"></h3>',
      '      <button type="button" class="wolf-globe-btn" data-act="close-card" aria-label="Close details">Close</button>',
      '    </div>',
      '    <p class="wolf-info-body"></p>',
      '    <div class="wolf-info-actions">',
      '      <a class="wolf-info-link" href="/sanctuary.html">Open Route</a>',
      '    </div>',
      '  </div>',
      '</div>'
    ].join('\n');

    const plane = host.querySelector('.wolf-globe-plane');
    const stage = host.querySelector('.wolf-globe-stage');
    const card = host.querySelector('.wolf-info-card');
    const cardTitle = host.querySelector('.wolf-info-title');
    const cardBody = host.querySelector('.wolf-info-body');
    const cardLink = host.querySelector('.wolf-info-link');

    const clampPan = () => {
      const maxPan = 120 * scale;
      panX = Math.max(-maxPan, Math.min(maxPan, panX));
      panY = Math.max(-maxPan, Math.min(maxPan, panY));
    };

    const applyTransform = () => {
      scale = Math.max(0.85, Math.min(3.5, scale));
      clampPan();
      plane.style.transform = `translate3d(${panX}px, ${panY}px, 0) scale(${scale})`;
    };

    const selectEvent = (ev, btn) => {
      host.querySelectorAll('.wolf-marker').forEach((m) => m.setAttribute('aria-selected', 'false'));
      if (btn) btn.setAttribute('aria-selected', 'true');
      cardTitle.textContent = `${ev.priority}: ${ev.title}`;
      cardBody.textContent = ev.summary;
      cardLink.href = ev.route;
      card.dataset.open = 'true';
    };

    events.forEach((ev) => {
      const pos = project(ev.lat, ev.lon);
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'wolf-marker';
      btn.dataset.priority = ev.priority;
      btn.setAttribute('aria-selected', 'false');
      btn.setAttribute('aria-label', `${ev.title}, ${ev.priority}`);
      btn.style.left = `${pos.x}%`;
      btn.style.top = `${pos.y}%`;
      btn.textContent = ev.priority;
      btn.addEventListener('pointerdown', (e) => e.stopPropagation());
      btn.addEventListener('click', () => selectEvent(ev, btn));
      plane.appendChild(btn);
    });

    host.querySelector('[data-act="zoom-in"]').addEventListener('click', () => { scale += 0.35; applyTransform(); });
    host.querySelector('[data-act="zoom-out"]').addEventListener('click', () => { scale -= 0.35; applyTransform(); });
    host.querySelector('[data-act="reset"]').addEventListener('click', () => { scale = 1; panX = 0; panY = 0; applyTransform(); });
    host.querySelector('[data-act="close-card"]').addEventListener('click', () => {
      card.dataset.open = 'false';
      host.querySelectorAll('.wolf-marker').forEach((m) => m.setAttribute('aria-selected', 'false'));
    });

    stage.addEventListener('pointerdown', (e) => {
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      stage.setPointerCapture(e.pointerId);
      if (pointers.size === 2) {
        const [a, b] = [...pointers.values()];
        pinchStartDist = Math.hypot(b.x - a.x, b.y - a.y) || 1;
        pinchStartScale = scale;
      }
    });

    stage.addEventListener('pointermove', (e) => {
      if (!pointers.has(e.pointerId)) return;
      const prev = pointers.get(e.pointerId);
      const next = { x: e.clientX, y: e.clientY };
      pointers.set(e.pointerId, next);

      if (pointers.size === 1) {
        panX += next.x - prev.x;
        panY += next.y - prev.y;
        applyTransform();
      } else if (pointers.size === 2 && pinchStartDist) {
        const [a, b] = [...pointers.values()];
        const dist = Math.hypot(b.x - a.x, b.y - a.y) || pinchStartDist;
        scale = pinchStartScale * (dist / pinchStartDist);
        applyTransform();
      }
    });

    const releasePointer = (e) => {
      pointers.delete(e.pointerId);
      if (pointers.size < 2) pinchStartDist = null;
    };
    stage.addEventListener('pointerup', releasePointer);
    stage.addEventListener('pointercancel', releasePointer);
  }

  window.initWolfGlobe = initWolfGlobe;
  document.addEventListener('DOMContentLoaded', () => {
    if (document.querySelector('#wolf-event-globe')) initWolfGlobe('#wolf-event-globe');
  });
})();
