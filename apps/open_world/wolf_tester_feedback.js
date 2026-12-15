(() => {
  const KEY = "wolf_tester_flaws_v1";
  const jsErrors = [];
  window.addEventListener("error", (e) => jsErrors.push(`${e.message} (${e.filename?.split("/").pop()}:${e.lineno})`));
  window.addEventListener("unhandledrejection", (e) => jsErrors.push(`Promise: ${String(e.reason)}`));

  const topRight = document.querySelectorAll("#top-bar > div")[1];
  if (topRight) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.id = "btn-flaw-report";
    btn.className = "hud-btn danger";
    btn.textContent = "FLAW [F]";
    topRight.prepend(btn);
    btn.addEventListener("click", openFlawModal);
  }

  function snapshot() {
    return {
      ts: new Date().toISOString(),
      sector: document.getElementById("hud-sector")?.textContent || "unknown",
      mode: document.getElementById("hud-mode")?.textContent || "unknown",
      stats: document.getElementById("hud-stats")?.textContent || "unknown",
      pad: document.getElementById("hud-pad")?.textContent || "PAD: NONE",
      radio: document.getElementById("sel-radio-channel")?.value || "432HZ",
      viewport: `${window.innerWidth}x${window.innerHeight}`,
      errors: jsErrors.slice(-5)
    };
  }

  function openFlawModal() {
    const modal = document.getElementById("modal-backdrop");
    const title = document.getElementById("modal-title");
    const body = document.getElementById("modal-body");
    if (!modal || !title || !body) return;
    const snap = snapshot();
    title.textContent = "Brutal Tester Feedback & Bug Telemetry";
    modal.style.display = "block";
    body.innerHTML = `
      <p style="color:#fca5a5;font-size:0.84rem;margin-bottom:8px;">Do not sugarcoat it—tell us what feels broken, clunky, boring, or unbalanced.</p>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px;">
        <select id="flaw-cat" style="padding:7px;border-radius:6px;border:1px solid #334155;background:#0f172a;color:#f8fafc;">
          <option value="BROKEN_BUG">Broken / Crash / Bug</option>
          <option value="CONTROLS_CLUNKY">Controls / Touch / Pad Clunky</option>
          <option value="COMBAT_POKER_BALANCE">Fight Matrix / Poker Unbalanced</option>
          <option value="UI_AUDIO_FRICTION">UI / Audio / Readability Friction</option>
        </select>
        <input id="flaw-handle" type="text" placeholder="Your Name / Handle (optional)" style="padding:7px;border-radius:6px;border:1px solid #334155;background:#0f172a;color:#f8fafc;" />
      </div>
      <textarea id="flaw-text" rows="4" placeholder="What went wrong or annoyed you? Be blunt..." style="width:100%;padding:8px;border-radius:6px;border:1px solid #334155;background:#0f172a;color:#f8fafc;margin-bottom:8px;"></textarea>
      <pre style="padding:7px;border-radius:6px;background:#020617;border:1px solid #1e293b;font-size:0.72rem;color:#94a3b8;overflow-x:auto;margin-bottom:8px;">${JSON.stringify(snap)}</pre>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="hud-btn danger" id="flaw-save">Log Flaw &amp; Copy Report</button>
        <button type="button" class="hud-btn" id="flaw-share">Copy Tester Invite Link</button>
      </div>
      <p id="flaw-status" style="margin-top:8px;font-size:0.8rem;color:#6ee7b7;"></p>`;

    document.getElementById("flaw-save").addEventListener("click", async () => {
      const entry = {
        category: document.getElementById("flaw-cat").value,
        tester: document.getElementById("flaw-handle").value.trim() || "Anonymous",
        note: document.getElementById("flaw-text").value.trim(),
        telemetry: snap
      };
      if (!entry.note) { document.getElementById("flaw-status").textContent = "Write what broke or felt off first."; return; }
      const list = (() => { try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch { return []; } })();
      list.unshift(entry);
      try { localStorage.setItem(KEY, JSON.stringify(list.slice(0, 50))); } catch {}
      if (window.WolfTelemetry) { window.WolfTelemetry.emit(`wolf.flaw.${entry.category.toLowerCase()}`, entry, "OpenWorldPlaytest"); }
      const formatted = `[W.O.L.F. FLAW REPORT | ${entry.category}] (${entry.tester}): ${entry.note} | Telemetry: ${JSON.stringify(snap)}`;
      try { await navigator.clipboard.writeText(formatted); } catch {}
      document.getElementById("flaw-status").textContent = `Saved locally (#${list.length}) & copied full telemetry report to clipboard!`;
    });

    document.getElementById("flaw-share").addEventListener("click", async () => {
      const msg = `Break my build — test Dreams of Chaos (Open World, 3-Seat Hold'em, 4x4 Fight Matrix & Controller Arena) and send me your harshest negative feedback: ${window.location.href}`;
      try { await navigator.clipboard.writeText(msg); } catch {}
      document.getElementById("flaw-status").textContent = "Tester invite + URL copied to clipboard!";
    });
  }

  window.addEventListener("keydown", (e) => { if (e.code === "KeyF" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)) openFlawModal(); });
})();
