/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
(function () {
  "use strict";

  const SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎";
  const STORAGE_KEY = "wolf_abuse_handoff_receipts_v1";
  const MOUNT_FLAG = "__WOLF_ABUSE_REPORT_MOUNTED__";

  if (window[MOUNT_FLAG] || document.getElementById("wolf-abuse-dock")) {
    return;
  }
  window[MOUNT_FLAG] = true;

  const CHANNELS = [
    {
      id: "immediate-911",
      label: "Immediate Danger — Call / Text 911",
      category: "emergency",
      target: "tel:911",
      note: "Active violence, life-safety threat, or child/animal in immediate peril."
    },
    {
      id: "child-abuse",
      label: "Child Abuse / Neglect — Childhelp (US)",
      category: "child",
      target: "tel:18004224453",
      note: "1-800-422-4453 (call/text) • Always pair with 911 if immediate danger."
    },
    {
      id: "crisis-988",
      label: "Mental Health / Crisis — 988",
      category: "crisis",
      target: "tel:988",
      note: "Call or text 988 for de-escalation and mobile crisis routing."
    },
    {
      id: "domestic-elder",
      label: "Domestic / Elder / Vulnerable Adult — 211 & Local",
      category: "adult",
      target: "tel:211",
      note: "Route to 211 or Georgia APS/DV dispatch; do not confront an abuser."
    },
    {
      id: "animal-cruelty",
      label: "Animal Abuse / Neglect — Dispatch & Local Control",
      category: "animal",
      target: "tel:911",
      note: "Observe from safe distance; record GPS/cross-streets, time, and plate if safe."
    }
  ];

  const STYLES = [
    "#wolf-abuse-dock{position:fixed;right:16px;bottom:68px;z-index:99940;font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace}",
    "#wolf-abuse-btn{background:#142220;color:#7CFF6B;border:1px solid #8B1E24;border-left:4px solid #8B1E24;padding:9px 13px;border-radius:6px;font-weight:700;font-size:12px;letter-spacing:.04em;cursor:pointer;box-shadow:0 8px 24px rgba(0,0,0,.55)}",
    "#wolf-abuse-btn:hover{background:#1b2f2c;border-color:#c62832}",
    "#wolf-abuse-modal[hidden]{display:none}",
    "#wolf-abuse-modal{position:fixed;inset:0;z-index:99980;background:rgba(7,11,13,.84);display:flex;align-items:center;justify-content:center;padding:16px}",
    ".wolf-abuse-panel{width:100%;max-width:540px;background:#0f181a;color:#d7e5e2;border:1px solid #25413d;border-top:3px solid #8B1E24;border-radius:8px;padding:18px;box-shadow:0 20px 50px rgba(0,0,0,.75);font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace}",
    ".wolf-abuse-head{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:10px}",
    ".wolf-abuse-title{margin:0;font-size:15px;color:#7CFF6B}",
    ".wolf-abuse-close{background:#182528;color:#d7e5e2;border:1px solid #355450;border-radius:4px;padding:4px 10px;cursor:pointer}",
    ".wolf-abuse-guardrail{font-size:12px;line-height:1.45;color:#9ec0ba;background:#132022;border-left:3px solid #2f6f5e;padding:8px 10px;margin-bottom:12px}",
    ".wolf-abuse-list{display:grid;gap:8px;margin-bottom:12px}",
    ".wolf-abuse-item{display:flex;flex-direction:column;gap:3px;padding:10px 12px;background:#131f22;border:1px solid #263f42;border-radius:6px;color:#e6f2ef;text-decoration:none}",
    ".wolf-abuse-item:hover{border-color:#7CFF6B}",
    ".wolf-abuse-item strong{color:#7CFF6B;font-size:13px}",
    ".wolf-abuse-item span{font-size:12px;color:#a8c2bd}",
    ".wolf-abuse-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between}",
    ".wolf-abuse-log-btn{background:#1b362d;color:#7CFF6B;border:1px solid #3c7a64;border-radius:5px;padding:8px 12px;font-size:12px;font-weight:700;cursor:pointer}",
    ".wolf-abuse-status{font-size:11px;color:#9ec0ba}"
  ].join("");

  function loadReceipts() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch (_) {
      return [];
    }
  }

  function recordAnonHandoff(category, includeCoords) {
    const receipts = loadReceipts();
    const entry = {
      ts: new Date().toISOString(),
      category: category || "general",
      pii_stored: false,
      region_hint: "GA-US",
      coords: null,
      sig: SIGNATURE
    };

    const commit = (finalEntry) => {
      receipts.push(finalEntry);
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(receipts.slice(-200)));
      } catch (_) {}
      window.dispatchEvent(new CustomEvent("wolf:abuse_handoff_logged", { detail: finalEntry }));
      return finalEntry;
    };

    if (includeCoords && navigator.geolocation) {
      return new Promise((resolve) => {
        navigator.geolocation.getCurrentPosition(
          (pos) => {
            entry.coords = {
              lat: Number(pos.coords.latitude.toFixed(3)),
              lon: Number(pos.coords.longitude.toFixed(3))
            };
            resolve(commit(entry));
          },
          () => resolve(commit(entry)),
          { timeout: 2500, maximumAge: 60000 }
        );
      });
    }
    return Promise.resolve(commit(entry));
  }

  function mount() {
    if (!document.body || document.getElementById("wolf-abuse-dock")) return;

    if (!document.getElementById("wolf-abuse-style")) {
      const styleEl = document.createElement("style");
      styleEl.id = "wolf-abuse-style";
      styleEl.textContent = STYLES;
      document.head.appendChild(styleEl);
    }

    const dock = document.createElement("div");
    dock.id = "wolf-abuse-dock";
    dock.innerHTML =
      '<button id="wolf-abuse-btn" type="button" aria-haspopup="dialog" aria-controls="wolf-abuse-modal">' +
      "REPORT ABUSE • ALL-LIFE</button>";

    const modal = document.createElement("div");
    modal.id = "wolf-abuse-modal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-labelledby", "wolf-abuse-title");
    modal.hidden = true;

    const itemsHtml = CHANNELS.map(
      (ch) =>
        '<a class="wolf-abuse-item" href="' +
        ch.target +
        '" data-wolf-category="' +
        ch.category +
        '"><strong>' +
        ch.label +
        "</strong><span>" +
        ch.note +
        "</span></a>"
    ).join("");

    modal.innerHTML =
      '<div class="wolf-abuse-panel">' +
      '<div class="wolf-abuse-head">' +
      '<h2 id="wolf-abuse-title" class="wolf-abuse-title">Priority One — Report Abuse (All-Life)</h2>' +
      '<button type="button" class="wolf-abuse-close" id="wolf-abuse-close">Close</button>' +
      "</div>" +
      '<div class="wolf-abuse-guardrail">' +
      "No names, addresses, or raw media are stored here. Safety first: keep distance, " +
      "do not confront an abuser, and hand off directly to emergency/official channels." +
      "</div>" +
      '<div class="wolf-abuse-list">' +
      itemsHtml +
      "</div>" +
      '<div class="wolf-abuse-actions">' +
      '<button type="button" class="wolf-abuse-log-btn" id="wolf-abuse-gps-receipt">' +
      "Log Anon Coarse-GPS Handoff</button>" +
      '<span class="wolf-abuse-status" id="wolf-abuse-status">Ready • Zero-PII mode</span>' +
      "</div></div>";

    document.body.appendChild(dock);
    document.body.appendChild(modal);

    const openBtn = document.getElementById("wolf-abuse-btn");
    const closeBtn = document.getElementById("wolf-abuse-close");
    const gpsBtn = document.getElementById("wolf-abuse-gps-receipt");
    const statusEl = document.getElementById("wolf-abuse-status");

    openBtn.addEventListener("click", () => {
      modal.hidden = false;
      closeBtn.focus();
    });

    closeBtn.addEventListener("click", () => {
      modal.hidden = true;
      openBtn.focus();
    });

    modal.addEventListener("click", (e) => {
      if (e.target === modal) {
        modal.hidden = true;
        openBtn.focus();
      }
    });

    modal.querySelectorAll("[data-wolf-category]").forEach((link) => {
      link.addEventListener("click", () => {
        const cat = link.getAttribute("data-wolf-category") || "general";
        recordAnonHandoff(cat, false).then((entry) => {
          statusEl.textContent = "Routed: " + entry.category + " (no PII)";
        });
      });
    });

    gpsBtn.addEventListener("click", async () => {
      statusEl.textContent = "Capturing coarse coords...";
      const entry = await recordAnonHandoff("coarse-gps-handoff", true);
      statusEl.textContent = entry.coords
        ? "Logged " + entry.coords.lat + ", " + entry.coords.lon + " (local only)"
        : "Logged anon handoff (no GPS)";
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
