window.WolfSiteNav = (() => {
  const advisory = "Chaos FM Advisory: Hemi-Sync & binaural presets may include audio distortion; never use while driving or operating machinery.";
  function mount(selector = "#wolf-site-nav") {
    const el = document.querySelector(selector);
    if (!el) return;
    el.innerHTML = `
      <nav style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:8px 12px;background:#0d1216;border:1px solid #2f6f52;font-size:0.88rem;">
        <a href="./index.html" style="color:#479c74;text-decoration:none;">Hub</a>
        <a href="./chaos-broadcast.html" style="color:#b59038;text-decoration:none;">Chaos TV / FM</a>
        <a href="./theater.html" style="color:#e6ece8;text-decoration:none;">Theater</a>
        <a href="./preview-poindexter.html" style="color:#4a6f8a;text-decoration:none;">Customer Bays (Locked)</a>
      </nav>
      <div style="margin-top:6px;padding:6px 10px;background:#080b0e;border-left:3px solid #8c1d24;color:#c9d4ce;font-size:0.78rem;">${advisory}</div>
    `;
  }
  return { mount, advisory };
})();
