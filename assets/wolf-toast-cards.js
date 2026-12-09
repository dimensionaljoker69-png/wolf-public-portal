/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
(function (global) {
  "use strict";

  const active = new Map();
  const shownViews = new Set();
  const MAX_CARDS = 3;

  function getRack() {
    let rack = document.getElementById("wolf-toast-rack");
    if (!rack) {
      rack = document.createElement("aside");
      rack.id = "wolf-toast-rack";
      rack.className = "wolf-toast-rack";
      rack.setAttribute("aria-live", "polite");
      rack.setAttribute("aria-label", "Portal information cards");
      document.body.appendChild(rack);
    }
    return rack;
  }

  function dismiss(id) {
    const item = active.get(id);
    if (!item) return;
    if (item.timer) clearTimeout(item.timer);
    item.el.classList.remove("show");
    item.el.classList.add("hide");
    setTimeout(() => {
      if (item.el.parentNode) item.el.parentNode.removeChild(item.el);
      active.delete(id);
    }, 230);
  }

  function clearAll() {
    Array.from(active.keys()).forEach((id) => dismiss(id));
  }

  function show(opts) {
    const cfg = Object.assign(
      {
        id: "wt-" + Date.now() + "-" + Math.random().toString(36).slice(2, 6),
        variant: "resource", // safety | resource | advisory | sync
        tag: "INFO",
        title: "",
        message: "",
        duration: 9000
      },
      opts || {}
    );

    if (active.has(cfg.id)) {
      dismiss(cfg.id);
    }

    if (active.size >= MAX_CARDS) {
      const oldest = active.keys().next().value;
      if (oldest) dismiss(oldest);
    }

    const rack = getRack();
    const card = document.createElement("div");
    card.className = "wolf-toast-card";
    card.dataset.variant = cfg.variant;
    card.setAttribute("role", cfg.variant === "safety" ? "alert" : "status");

    const top = document.createElement("div");
    top.className = "wolf-toast-top";

    const tag = document.createElement("span");
    tag.className = "wolf-toast-tag";
    tag.textContent = cfg.tag;

    const close = document.createElement("button");
    close.type = "button";
    close.className = "wolf-toast-close";
    close.setAttribute("aria-label", "Dismiss card");
    close.textContent = "×";
    close.addEventListener("click", () => dismiss(cfg.id));

    top.appendChild(tag);
    top.appendChild(close);
    card.appendChild(top);

    if (cfg.title) {
      const h = document.createElement("h4");
      h.className = "wolf-toast-title";
      h.textContent = cfg.title;
      card.appendChild(h);
    }

    if (cfg.message) {
      const p = document.createElement("p");
      p.className = "wolf-toast-msg";
      p.textContent = cfg.message;
      card.appendChild(p);
    }

    const item = {
      el: card,
      timer: null,
      remaining: cfg.duration,
      started: 0
    };

    if (cfg.duration > 0) {
      const bar = document.createElement("div");
      bar.className = "wolf-toast-bar";
      card.appendChild(bar);

      const runTimer = () => {
        item.started = Date.now();
        bar.style.transition = `transform ${item.remaining}ms linear`;
        requestAnimationFrame(() => {
          bar.style.transform = "scaleX(0)";
        });
        item.timer = setTimeout(() => dismiss(cfg.id), item.remaining);
      };

      const pauseTimer = () => {
        if (!item.timer) return;
        clearTimeout(item.timer);
        item.timer = null;
        const elapsed = Date.now() - item.started;
        item.remaining = Math.max(900, item.remaining - elapsed);
        const ratio = Math.max(0, item.remaining / cfg.duration);
        bar.style.transition = "none";
        bar.style.transform = `scaleX(${ratio})`;
      };

      card.addEventListener("mouseenter", pauseTimer);
      card.addEventListener("mouseleave", runTimer);
      card.addEventListener("touchstart", pauseTimer, { passive: true });
      card.addEventListener("focusin", pauseTimer);
      card.addEventListener("focusout", runTimer);

      requestAnimationFrame(() => {
        card.classList.add("show");
        runTimer();
      });
    } else {
      requestAnimationFrame(() => card.classList.add("show"));
    }

    rack.appendChild(card);
    active.set(cfg.id, item);
    return cfg.id;
  }

  function triggerSafetyCards(force) {
    if (!force && shownViews.has("safety")) return;
    shownViews.add("safety");

    show({
      id: "wolf-safety-911-card",
      variant: "safety",
      tag: "SAFETY HUB",
      title: "Immediate Emergency Routing",
      message:
        "If an active life-threatening emergency is occurring, call 911 or local emergency services first before submitting portal reports.",
      duration: 10500
    });

    setTimeout(() => {
      show({
        id: "wolf-safety-map-card",
        variant: "sync",
        tag: "SAFETY MAP",
        title: "Regional Waypoints & Offline Queue",
        message:
          "Use the Safety Map to inspect regional coordinates and shelters. Reports submitted without signal are queued locally and sync automatically.",
        duration: 9000
      });
    }, 550);
  }

  function triggerResourceCards(force) {
    if (!force && shownViews.has("resources")) return;
    shownViews.add("resources");

    show({
      id: "wolf-resource-open-card",
      variant: "resource",
      tag: "RESOURCE HUB",
      title: "Open Community Aid Directory",
      message:
        "Shelter, food, utility, and emergency support listings are free to browse with no account gate. Cached manifests remain available offline.",
      duration: 10000
    });

    setTimeout(() => {
      show({
        id: "wolf-resource-verify-card",
        variant: "advisory",
        tag: "FIELD ADVISORY",
        title: "Verify Availability Before Travel",
        message:
          "Shelter capacity and distribution hours can shift rapidly during severe weather. Confirm current status before heading out.",
        duration: 8500
      });
    }, 600);
  }

  function wirePortalObservers() {
    const path = (window.location.pathname || "").toLowerCase();

    // Standalone Resource Hub (help.html or services.html)
    if (/\/(help|services)(\.html)?\/?$/.test(path)) {
      triggerResourceCards(false);
    }

    // SPA views inside index.html (#view-safety, #view-survival)
    const safetyView = document.getElementById("view-safety");
    const survivalView = document.getElementById("view-survival");

    if (safetyView && safetyView.classList.contains("active-view")) {
      triggerSafetyCards(false);
    }
    if (survivalView && survivalView.classList.contains("active-view")) {
      triggerResourceCards(false);
    }

    const viewSections = document.querySelectorAll(".view-section");
    if (viewSections.length > 0 && typeof MutationObserver !== "undefined") {
      const observer = new MutationObserver((mutations) => {
        for (const m of mutations) {
          if (m.attributeName === "class") {
            const target = m.target;
            if (target.classList && target.classList.contains("active-view")) {
              if (target.id === "view-safety") triggerSafetyCards(false);
              if (target.id === "view-survival") triggerResourceCards(false);
            }
          }
        }
      });
      viewSections.forEach((sec) => observer.observe(sec, { attributes: true }));
    }

    window.addEventListener("offline", () => {
      show({
        id: "wolf-net-offline",
        variant: "advisory",
        tag: "OFFLINE MODE",
        title: "Connection Lost — Local Cache Active",
        message:
          "You can continue viewing cached safety and resource info. Any submitted requests will queue on this device until signal returns.",
        duration: 8500
      });
    });

    window.addEventListener("online", () => {
      show({
        id: "wolf-net-online",
        variant: "resource",
        tag: "LINK RESTORED",
        title: "Connection Restored",
        message:
          "Network link is back online. Any queued offline submissions are syncing automatically.",
        duration: 6000
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", wirePortalObservers);
  } else {
    wirePortalObservers();
  }

  global.WolfInfoToast = {
    show,
    dismiss,
    clearAll,
    triggerSafetyCards,
    triggerResourceCards
  };
})(window);
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
