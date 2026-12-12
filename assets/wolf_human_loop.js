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
