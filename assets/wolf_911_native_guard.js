(() => {
  const is911 = (href) => typeof href === "string" && /tel:\s*911\b/i.test(href.trim());
  document.addEventListener("click", (ev) => {
    const link = ev.target && ev.target.closest ? ev.target.closest("a[href]") : null;
    if (!link || !is911(link.getAttribute("href"))) return;
    ev.stopImmediatePropagation();
    window.location.assign("tel:911");
  }, true);
})();
