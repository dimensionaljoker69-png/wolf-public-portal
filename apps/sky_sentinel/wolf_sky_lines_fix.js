const WOLF_LED_STEP_MS = 650; const WOLF_AUTOPLAY_ON_LOAD = false;
(function () {
  const LABEL_MAP = [
    [/^URGENT WATCH$/i, "CHANGES FAST (SAFE)"],
    [/^PRIME TARGET$/i, "GOOD TO CHECK"],
    [/^Field Notes(?:\s*\(.*\))?$/i, "Our Build Log"],
    [/^LIGHT CURVE.*$/i, "2-Month Brightness Flipbook"]
  ];

  function fixHeaderAndButtons() {
    const floatRx = /Return to Hub|Field Notes|Our Build Log|\bEN\b/i;
    document.querySelectorAll("a, button").forEach((el) => {
      const txt = (el.textContent || "").trim();
      if (!floatRx.test(txt)) return;
      el.style.position = "static";
      el.style.transform = "none";
      el.style.margin = "0";
      el.style.minHeight = "44px";
      el.style.whiteSpace = "nowrap";
      if (/^Field Notes$/i.test(txt)) {
        el.textContent = "Our Build Log";
        el.title = "Our Sky Sentinel build & observation log (not a personal notepad).";
      }
    });

    const header = document.querySelector("header, .topbar, .sky-header, [class*='header']");
    if (header) {
      header.style.display = "flex";
      header.style.flexWrap = "wrap";
      header.style.alignItems = "center";
      header.style.gap = "8px 10px";
      header.style.overflow = "visible";
    }
  }

  function applyCalmLabels() {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const edits = [];
    let node;
    while ((node = walker.nextNode())) {
      const parent = node.parentElement;
      if (!parent || /^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA|INPUT)$/i.test(parent.tagName)) continue;
      const raw = (node.nodeValue || "").trim();
      if (!raw) continue;
      let next = raw;
      for (const [rx, replacement] of LABEL_MAP) {
        if (rx.test(next)) next = next.replace(rx, replacement);
      }
      if (next !== raw) edits.push([node, next]);
    }
    edits.forEach(([n, val]) => { n.nodeValue = val; });

    const diag = Array.from(document.querySelectorAll("div, p, span")).find((el) =>
      /Physics Diagnosis:/i.test(el.textContent || "") && el.children.length < 3
    );
    if (diag && !document.getElementById("wolf-kid-banner")) {
      const banner = document.createElement("div");
      banner.id = "wolf-kid-banner";
      banner.textContent = "Plain check: Distant space light — no danger to Earth. Smaller Mag number = brighter.";
      banner.style.cssText =
        "margin-top:6px;padding:6px 8px;border-radius:6px;font-size:12px;" +
        "background:#151d24;color:#d6e4f0;border:1px solid rgba(140,175,205,0.28);";
      diag.parentElement.insertBefore(banner, diag.nextSibling);
    }
  }

  function mountLightCurveHelp() {
    if (document.getElementById("wolf-lc-help-btn")) return;
    const target = Array.from(document.querySelectorAll("div, span, h2, h3, h4, p")).find((el) =>
      el.childNodes.length && /LIGHT CURVE|Brightness Flipbook/i.test(el.textContent || "") &&
      el.textContent.trim().length < 60
    );
    if (!target) return;

    const btn = document.createElement("button");
    btn.id = "wolf-lc-help-btn";
    btn.type = "button";
    btn.textContent = "? What is this";
    btn.style.cssText =
      "margin-left:8px;min-height:28px;padding:2px 8px;font-size:11px;font-weight:700;" +
      "border-radius:4px;border:1px solid rgba(124,196,255,0.45);background:#17202a;" +
      "color:#cfe6ff;cursor:pointer;vertical-align:middle;";

    const note = document.createElement("div");
    note.id = "wolf-lc-help-note";
    note.style.cssText =
      "display:none;margin:6px 0 0 0;padding:8px 10px;font-size:12px;line-height:1.4;" +
      "color:#d8e2ec;background:rgba(12,18,24,0.95);border:1px solid rgba(124,196,255,0.3);" +
      "border-radius:6px;";
    note.innerHTML =
      "<strong>Brightness over 2 months.</strong> Higher = brighter (smaller Mag numbers like 15.1m are brighter than 20.3m). " +
      "Colored dots are real sightings; <strong>▽</strong> means too dim to catch that night.";

    btn.addEventListener("click", () => {
      const open = note.style.display === "block";
      note.style.display = open ? "none" : "block";
      btn.textContent = open ? "? What is this" : "Hide note";
    });

    target.appendChild(btn);
    target.parentElement.insertBefore(note, target.nextSibling);
  }

  function runAll() {
    fixHeaderAndButtons();
    applyCalmLabels();
    mountLightCurveHelp();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", runAll);
  } else {
    runAll();
  }
})();

/* WOLF_SKY_AUTO_ZOOM */
window.__WOLF_SKY_CONFIG = Object.assign({autoZoom:true,gridRings:6,gridSpokes:12,cardClearancePx:132,notesNamespace:'afn_sky_'}, window.__WOLF_SKY_CONFIG || {});
