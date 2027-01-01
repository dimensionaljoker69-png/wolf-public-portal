// W.O.L.F. Direct Human-in-the-Loop, Face-to-Face (Google Meet) & 911 Emergency Dock
(function () {
  "use strict";
  if (window.__WOLF_HUMAN_LOOP_LOADED__) return;
  window.__WOLF_HUMAN_LOOP_LOADED__ = true;

  var DIRECT_TEL = "6787480033";
  var DIRECT_DISPLAY = "678-748-0033";
  // Optional: paste your Google Calendar Appointment Schedule URL here for 1-tap booked Google Meet slots.
  // When blank, the Face-to-Face button texts 678-748-0033 directly to request a private Google Meet link.
  var MEET_BOOKING_URL = "";

  function buildSmsHref(topic, note) {
    var page = window.location.pathname || "/";
    var cleanNote = (note || "").trim();
    var msg = "[W.O.L.F. Direct | " + topic + " | Page: " + page + "]";
    if (cleanNote) msg += " " + cleanNote;
    return "sms:" + DIRECT_TEL + "?&body=" + encodeURIComponent(msg);
  }

  function buildMeetHref(topic, note) {
    if (MEET_BOOKING_URL) return MEET_BOOKING_URL;
    var page = window.location.pathname || "/";
    var cleanNote = (note || "").trim();
    var msg = "[W.O.L.F. FACE-TO-FACE | Google Meet Request | " + topic + " | Page: " + page + "] Requesting a live Google Meet video link.";
    if (cleanNote) msg += " Note: " + cleanNote;
    return "sms:" + DIRECT_TEL + "?&body=" + encodeURIComponent(msg);
  }

  function mount() {
    if (!document.body) return;

    var host = document.createElement("div");
    host.id = "wolf-human-loop-host";
    host.style.cssText = "position:fixed;right:14px;bottom:calc(14px + env(safe-area-inset-bottom, 0px));z-index:2147483000;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;";
    document.body.appendChild(host);

    var root = host.attachShadow({ mode: "open" });
    var meetTargetAttrs = MEET_BOOKING_URL ? ' target="_blank" rel="noopener noreferrer"' : "";
    var meetLabel = MEET_BOOKING_URL ? "Book Face-to-Face (Google Meet)" : "Face-to-Face Video (Request Google Meet)";

    root.innerHTML = [
      "<style>",
      "  * { box-sizing: border-box; }",
      "  .pill {",
      "    display: inline-flex; align-items: center; gap: 8px;",
      "    background: rgba(11, 17, 22, 0.94); color: #eef3f7;",
      "    border: 1px solid #b59038; border-radius: 999px;",
      "    padding: 9px 14px; font-size: 12px; font-weight: 700;",
      "    letter-spacing: 0.3px; cursor: pointer;",
      "    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45);",
      "  }",
      "  .pill:hover { background: #13202a; border-color: #f3d78a; }",
      "  .dot { width: 8px; height: 8px; border-radius: 50%; background: #22c55e; box-shadow: 0 0 8px #22c55e; }",
      "  .backdrop {",
      "    display: none; position: fixed; inset: 0;",
      "    background: rgba(4, 8, 12, 0.62); z-index: 1;",
      "  }",
      "  .backdrop.open { display: block; }",
      "  .panel {",
      "    display: none; position: fixed; right: 14px;",
      "    bottom: calc(60px + env(safe-area-inset-bottom, 0px));",
      "    width: min(370px, calc(100vw - 28px)); max-height: 84vh; overflow-y: auto;",
      "    background: #0b1116; color: #eef3f7;",
      "    border: 1px solid rgba(181, 144, 56, 0.75); border-radius: 14px;",
      "    box-shadow: 0 16px 42px rgba(0, 0, 0, 0.65); z-index: 2;",
      "    padding: 14px;",
      "  }",
      "  .panel.open { display: block; }",
      "  .hdr { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }",
      "  .title { font-size: 14px; font-weight: 800; color: #f3d78a; letter-spacing: 0.3px; }",
      "  .close {",
      "    background: transparent; color: #9bb0c1; border: 1px solid #24323f;",
      "    border-radius: 8px; padding: 3px 9px; font-size: 13px; cursor: pointer;",
      "  }",
      "  .close:hover { color: #eef3f7; border-color: #b59038; }",
      "  .emer {",
      "    background: rgba(153, 27, 27, 0.28); border: 1px solid #ef4444;",
      "    border-radius: 10px; padding: 10px; margin-bottom: 12px;",
      "  }",
      "  .emer-msg { font-size: 12.5px; font-weight: 800; color: #fecaca; margin: 0 0 8px; }",
      "  .emer-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }",
      "  .emer-btn {",
      "    display: block; text-align: center; text-decoration: none;",
      "    padding: 7px 6px; border-radius: 8px; font-size: 11.5px; font-weight: 800;",
      "    color: #fff; background: #b91c1c; border: 1px solid #f87171;",
      "  }",
      "  .emer-btn.alt { background: #1e293b; border-color: #475569; color: #e2e8f0; }",
      "  .sub { font-size: 12px; color: #b6c6d4; line-height: 1.45; margin: 0 0 10px; }",
      "  label { display: block; font-size: 11px; font-weight: 700; color: #f3d78a; margin: 8px 0 4px; text-transform: uppercase; letter-spacing: 0.4px; }",
      "  select, textarea {",
      "    width: 100%; background: #070b0e; color: #eef3f7;",
      "    border: 1px solid #24323f; border-radius: 8px; padding: 8px 10px;",
      "    font-size: 12.5px; font-family: inherit;",
      "  }",
      "  textarea { min-height: 56px; resize: vertical; }",
      "  .actions { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 10px; }",
      "  .btn {",
      "    display: block; text-align: center; text-decoration: none;",
      "    padding: 10px 8px; border-radius: 9px; font-size: 12.5px; font-weight: 800;",
      "  }",
      "  .btn-call { background: #1f6f4a; color: #fff; border: 1px solid #34d399; }",
      "  .btn-sms { background: #b59038; color: #080b0e; border: 1px solid #f3d78a; }",
      "  .btn-meet {",
      "    display: block; text-align: center; text-decoration: none; margin-top: 8px;",
      "    padding: 10px 10px; border-radius: 9px; font-size: 12.5px; font-weight: 800;",
      "    background: #123229; color: #d1fae5; border: 1px solid #34d399;",
      "  }",
      "  .btn-meet:hover { background: #164437; border-color: #6ee7b7; }",
      "  .hub-link {",
      "    display: block; text-align: center; margin-top: 8px; padding: 8px;",
      "    border-radius: 8px; border: 1px solid #24323f; color: #cbd5e1;",
      "    text-decoration: none; font-size: 12px; font-weight: 600;",
      "  }",
      "  .hub-link:hover { border-color: #b59038; color: #f3d78a; }",
      "  .ctx { margin-top: 8px; font-size: 10.5px; color: #7c93a6; text-align: center; }",
      "</style>",
      '<div class="backdrop" id="backdrop"></div>',
      '<section class="panel" id="panel" role="dialog" aria-label="Direct Human Contact, Face-to-Face Video, and Emergency Help">',
      '  <div class="hdr">',
      '    <span class="title">Direct Human Contact</span>',
      '    <button type="button" class="close" id="closeBtn" aria-label="Close">Close</button>',
      '  </div>',
      '  <div class="emer" role="alert">',
      '    <p class="emer-msg">If this is an emergency, call 911 immediately.</p>',
      '    <div class="emer-row">',
      '      <a class="emer-btn" href="tel:911">Call 911</a>',
      '      <a class="emer-btn alt" href="tel:988">988 Crisis</a>',
      '      <a class="emer-btn alt" href="tel:211">211 Help</a>',
      '    </div>',
      '  </div>',
      '  <p class="sub">Need something you cannot find, direct human verification, or a face-to-face video call? No bots and no runaround—reach us directly at <strong>' + DIRECT_DISPLAY + '</strong>.</p>',
      '  <label for="topic">What do you need?</label>',
      '  <select id="topic">',
      '    <option value="Need Direct Help">Need Direct Help</option>',
      '    <option value="Cannot Find Something">Can\'t Find Something</option>',
      '    <option value="Direct Human Verification">Direct Human Verification</option>',
      '    <option value="Face-to-Face Video (Google Meet)">Face-to-Face Video (Google Meet)</option>',
      '    <option value="Quote or Dispatch">Quote / Dispatch (Steel Daddies)</option>',
      '  </select>',
      '  <label for="note">Optional Quick Note (for Text / Video Request)</label>',
      '  <textarea id="note" maxlength="240" placeholder="Add a detail or good time to talk—this page link attaches automatically..."></textarea>',
      '  <div class="actions">',
      '    <a class="btn btn-call" href="tel:' + DIRECT_TEL + '">Call ' + DIRECT_DISPLAY + '</a>',
      '    <a class="btn btn-sms" id="smsLink" href="' + buildSmsHref("Need Direct Help", "") + '">Text Human</a>',
      '  </div>',
      '  <a class="btn-meet" id="meetLink" href="' + buildMeetHref("Need Direct Help", "") + '"' + meetTargetAttrs + '>' + meetLabel + '</a>',
      '  <a class="hub-link" href="/help">Open Full Safety &amp; Intake Hub (/help)</a>',
      '  <div class="ctx" id="ctxPath"></div>',
      '</section>',
      '<button type="button" class="pill" id="toggleBtn" aria-expanded="false" aria-controls="panel">',
      '  <span class="dot" aria-hidden="true"></span><span>Reach a Human &bull; 911</span>',
      '</button>'
    ].join("\n");

    var panel = root.getElementById("panel");
    var backdrop = root.getElementById("backdrop");
    var toggleBtn = root.getElementById("toggleBtn");
    var closeBtn = root.getElementById("closeBtn");
    var topicEl = root.getElementById("topic");
    var noteEl = root.getElementById("note");
    var smsLink = root.getElementById("smsLink");
    var meetLink = root.getElementById("meetLink");
    var ctxPath = root.getElementById("ctxPath");

    ctxPath.textContent = "Current page attached: " + (window.location.pathname || "/");

    function syncLinks() {
      smsLink.setAttribute("href", buildSmsHref(topicEl.value, noteEl.value));
      meetLink.setAttribute("href", buildMeetHref(topicEl.value, noteEl.value));
    }
    function setOpen(open) {
      panel.classList.toggle("open", open);
      backdrop.classList.toggle("open", open);
      toggleBtn.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) syncLinks();
    }

    topicEl.addEventListener("change", syncLinks);
    noteEl.addEventListener("input", syncLinks);
    toggleBtn.addEventListener("click", function () { setOpen(!panel.classList.contains("open")); });
    closeBtn.addEventListener("click", function () { setOpen(false); });
    backdrop.addEventListener("click", function () { setOpen(false); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && panel.classList.contains("open")) setOpen(false);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();

/* WOLF_UNIVERSAL_LIFELINE_FAILOVER_V1 */
(() => {
  if (window.__wolfLifelineFailoverLoaded) return;
  window.__wolfLifelineFailoverLoaded = true;

  const inAppsSubdir = window.location.pathname.includes("/apps/");
  const rootPrefix = inAppsSubdir ? "../../" : "";

  const LIFELINES = [
    { cat: "IMMEDIATE EMERGENCY", label: "Call 911 (US/CA Emergency)", href: "tel:911", detail: "Police, Fire, Ambulance — 24/7 Immediate Dispatch" },
    { cat: "IMMEDIATE EMERGENCY", label: "Call 112 (Global Emergency)", href: "tel:112", detail: "International Emergency Services — 24/7" },
    { cat: "CRISIS & MENTAL HEALTH", label: "Call 988 Suicide & Crisis Lifeline", href: "tel:988", detail: "Free, confidential 24/7 voice support (Press 1 for Veterans)" },
    { cat: "CRISIS & MENTAL HEALTH", label: "Text 988 Lifeline (SMS)", href: "sms:988", detail: "24/7 confidential text crisis support" },
    { cat: "CRISIS & MENTAL HEALTH", label: "Text HOME to 741741", href: "sms:741741", detail: "Crisis Text Line — 24/7 free SMS counselor" },
    { cat: "ESSENTIAL NEEDS & SHELTER", label: "Call 211 Community & Shelter Line", href: "tel:211", detail: "24/7 housing, food, utilities, healthcare & local relief" },
    { cat: "ESSENTIAL NEEDS & SHELTER", label: "211.org Online Resource Finder", href: "https://www.211.org/", detail: "Search local shelter, food banks, and emergency aid" },
    { cat: "SAFETY & DOMESTIC ABUSE", label: "Call 1-800-799-7233 (Domestic Violence)", href: "tel:18007997233", detail: "24/7 confidential safety planning & safe shelter routing" },
    { cat: "SUBSTANCE & RECOVERY", label: "Call 1-800-662-4357 (SAMHSA)", href: "tel:18006624357", detail: "24/7 treatment referral & mental health support" },
    { cat: "MEDICAL & POISON", label: "Call 1-800-222-1222 (Poison Control)", href: "tel:18002221222", detail: "24/7 emergency toxicology & exposure guidance" },
    { cat: "DISASTER RELIEF", label: "Call 1-800-985-5990 (Disaster Distress)", href: "tel:18009855990", detail: "24/7 crisis counseling for natural or human disasters" },
    { cat: "WORLDWIDE DIRECTORY", label: "Find A Helpline (130+ Countries)", href: "https://findahelpline.com/", detail: "Free, confidential local crisis lines worldwide" },
    { cat: "OFFLINE & NODE SANCTUARY", label: "Priority One Sanctuary Hub", href: rootPrefix + "sanctuary.html", detail: "Direct local protection & sanctuary protocols" },
    { cat: "OFFLINE & NODE SANCTUARY", label: "Offline Life-Saving Ark", href: rootPrefix + "WOLF_Offline_Life_Saving_Ark.html", detail: "Self-contained offline emergency & medical reference" },
    { cat: "OFFLINE & NODE SANCTUARY", label: "Guardian Beacon Mesh", href: rootPrefix + "apps/guardian_beacon/index.html", detail: "Local node beacon status & emergency routing" }
  ];

  function hardenLinks(scope) {
    (scope || document).querySelectorAll('a[href^="http"]').forEach((a) => {
      a.setAttribute("rel", "noopener noreferrer");
      if (!a.getAttribute("target")) a.setAttribute("target", "_blank");
    });
  }

  function mountFailoverDrawer() {
    if (document.getElementById("wolf-lifeline-failover-wrap")) return;

    const wrap = document.createElement("div");
    wrap.id = "wolf-lifeline-failover-wrap";
    wrap.style.cssText = "position:fixed;bottom:14px;right:14px;z-index:2147483646;font-family:system-ui,-apple-system,sans-serif;max-width:calc(100vw - 28px);";

    const toggleBtn = document.createElement("button");
    toggleBtn.type = "button";
    toggleBtn.id = "wolf-lifeline-toggle";
    toggleBtn.textContent = "24/7 Help & Failover Lines";
    toggleBtn.setAttribute("aria-expanded", "false");
    toggleBtn.style.cssText = "padding:10px 14px;border-radius:999px;border:2px solid #38bdf8;background:#09111e;color:#f8fafc;font-weight:700;font-size:0.9rem;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,0.55);";

    const panel = document.createElement("aside");
    panel.id = "wolf-lifeline-panel";
    panel.setAttribute("aria-label", "24/7 Universal Help and Failover Directory");
    panel.style.cssText = "display:none;margin-bottom:10px;width:360px;max-width:calc(100vw - 28px);max-height:72vh;overflow-y:auto;padding:14px;border-radius:12px;border:1px solid #38bdf8;background:#070d17;color:#e2e8f0;box-shadow:0 12px 32px rgba(0,0,0,0.75);";

    const header = document.createElement("div");
    header.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;border-bottom:1px solid #1e293b;padding-bottom:8px;";

    const title = document.createElement("strong");
    title.textContent = "Immediate Help & Failover Lines";
    title.style.cssText = "color:#38bdf8;font-size:1rem;";

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.textContent = "Close";
    closeBtn.style.cssText = "padding:4px 10px;border-radius:6px;border:1px solid #334155;background:#0f172a;color:#cbd5e1;cursor:pointer;font-size:0.8rem;";

    header.appendChild(title);
    header.appendChild(closeBtn);
    panel.appendChild(header);

    const notice = document.createElement("p");
    notice.textContent = "Zero tracking or logging. If the direct operator line or Meet room is busy or offline, use any 24/7 line below immediately:";
    notice.style.cssText = "margin:0 0 10px 0;font-size:0.82rem;color:#94a3b8;line-height:1.35;";
    panel.appendChild(notice);

    const list = document.createElement("div");
    list.style.cssText = "display:grid;gap:8px;";

    LIFELINES.forEach((item) => {
      const card = document.createElement("a");
      card.href = item.href;
      if (item.href.startsWith("http")) {
        card.target = "_blank";
        card.rel = "noopener noreferrer";
      }
      card.style.cssText = "display:block;padding:9px 11px;border-radius:8px;border:1px solid #1e293b;background:#0f172a;text-decoration:none;color:#f8fafc;";

      const badge = document.createElement("div");
      badge.textContent = item.cat;
      badge.style.cssText = "font-size:0.7rem;font-weight:700;letter-spacing:0.04em;color:#38bdf8;margin-bottom:2px;";

      const lbl = document.createElement("div");
      lbl.textContent = item.label;
      lbl.style.cssText = "font-weight:700;font-size:0.9rem;color:#f8fafc;";

      const det = document.createElement("div");
      det.textContent = item.detail;
      det.style.cssText = "font-size:0.78rem;color:#cbd5e1;margin-top:2px;";

      card.appendChild(badge);
      card.appendChild(lbl);
      card.appendChild(det);
      list.appendChild(card);
    });

    panel.appendChild(list);
    wrap.appendChild(panel);
    wrap.appendChild(toggleBtn);
    document.body.appendChild(wrap);

    function setOpen(open) {
      panel.style.display = open ? "block" : "none";
      toggleBtn.setAttribute("aria-expanded", open ? "true" : "false");
    }

    toggleBtn.addEventListener("click", () => setOpen(panel.style.display === "none"));
    closeBtn.addEventListener("click", () => setOpen(false));
    hardenLinks(document);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountFailoverDrawer);
  } else {
    mountFailoverDrawer();
  }
})();
