/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
(function () {
  "use strict";

  const KEY = "wolf_user_skin_choice_v1";
  const DEFAULT_SKIN = { id: "default", url: "", scrim: "rgba(10, 16, 18, 0.86)" };

  function applySkin(library, eventSkin) {
    const list = Array.isArray(library) ? library : [];
    const savedId = (() => {
      try { return localStorage.getItem(KEY) || ""; } catch (_) { return ""; }
    })();
    const chosen =
      list.find((item) => item.id === savedId) ||
      eventSkin ||
      DEFAULT_SKIN;

    const root = document.documentElement;
    root.style.setProperty("--wolf-user-bg", chosen.url ? 'url("' + chosen.url + '")' : "none");
    root.style.setProperty("--wolf-user-scrim", chosen.scrim || DEFAULT_SKIN.scrim);
    root.dataset.wolfActiveSkin = chosen.id;
  }

  window.WolfUserSkins = {
    apply: applySkin,
    setChoice(id) {
      try { localStorage.setItem(KEY, id); } catch (_) {}
    },
    reset() {
      try { localStorage.removeItem(KEY); } catch (_) {}
    }
  };
})();
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
