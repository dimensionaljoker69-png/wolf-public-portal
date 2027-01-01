/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
(function () {
  "use strict";

  function mountWolfSearchBar(opts) {
    const cfg = Object.assign({
      mountId: "wolf-search-mount",
      siteScope: "warriorsoflightbeastmode.com",
      placeholder: "Search Google..."
    }, opts || {});

    const host = document.getElementById(cfg.mountId);
    if (!host || host.dataset.wolfSearchMounted === "1") return;
    host.dataset.wolfSearchMounted = "1";

    host.innerHTML = [
      '<form class="wolf-search-form" role="search" style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">',
      '  <input type="search" name="q" placeholder="' + cfg.placeholder + '" aria-label="Google Search" ',
      '    style="flex:1;min-width:180px;padding:8px 12px;border-radius:8px;border:1px solid rgba(57,255,136,0.35);background:rgba(10,16,18,0.85);color:#e6fff2;">',
      '  <label style="display:inline-flex;align-items:center;gap:4px;font-size:12px;color:#b8d4c8;cursor:pointer;">',
      '    <input type="checkbox" data-wolf-site-scope> Site only',
      '  </label>',
      '  <button type="submit" style="padding:8px 14px;border-radius:8px;border:1px solid rgba(57,255,136,0.5);background:#142822;color:#39ff88;cursor:pointer;">Search</button>',
      '</form>'
    ].join("");

    const form = host.querySelector("form");
    const input = host.querySelector('input[name="q"]');
    const scopeBox = host.querySelector("[data-wolf-site-scope]");

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      const raw = (input.value || "").trim();
      if (!raw) return;
      const scoped = scopeBox && scopeBox.checked && cfg.siteScope
        ? "site:" + cfg.siteScope + " " + raw
        : raw;
      const url = "https://www.google.com/search?q=" + encodeURIComponent(scoped);
      window.open(url, "_blank", "noopener,noreferrer");
    });
  }

  window.WolfSearchBar = { mount: mountWolfSearchBar };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { mountWolfSearchBar(); });
  } else {
    mountWolfSearchBar();
  }
})();
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
