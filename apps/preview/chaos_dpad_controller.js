window.WolfDPad = (() => {
  function bind(containerSelector = "body") {
    const root = document.querySelector(containerSelector);
    if (!root) return;
    const focusables = () => [...root.querySelectorAll("button,a[href],[tabindex]:not([tabindex='-1'])")].filter(el => el.offsetParent !== null);
    let idx = 0;

    document.addEventListener("keydown", (e) => {
      const list = focusables();
      if (!list.length) return;
      if (["ArrowRight", "ArrowDown"].includes(e.key)) {
        e.preventDefault();
        idx = (idx + 1) % list.length;
        list[idx].focus();
      } else if (["ArrowLeft", "ArrowUp"].includes(e.key)) {
        e.preventDefault();
        idx = (idx - 1 + list.length) % list.length;
        list[idx].focus();
      } else if (e.key === "f" || e.key === "F") {
        if (!document.fullscreenElement && document.documentElement.requestFullscreen) {
          document.documentElement.requestFullscreen().catch(() => {});
        }
      }
    });
  }
  return { bind };
})();
