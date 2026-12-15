window.WolfCombat = (() => {
  const ROSTER_KEY = "wolf_custom_fighters_v1";
  const PRESETS = [
    { id: "dimensional-joker", name: "Dimensional Joker", style: "Aries Rift Striker", color: "#38bdf8", pow: 8, spd: 9, grd: 6, spr: 9, wins: 0 },
    { id: "cerberus-warden", name: "Cerberus Warden", style: "Citadel Bastion", color: "#f59e0b", pow: 9, spd: 5, grd: 10, spr: 8, wins: 0 },
    { id: "aries-vanguard", name: "Aries Vanguard", style: "Chaos Trickster", color: "#a855f7", pow: 7, spd: 10, grd: 6, spr: 9, wins: 0 },
    { id: "virgo-sentinel", name: "Virgo Sentinel", style: "Sanctuary Guardian", color: "#34d399", pow: 7, spd: 7, grd: 9, spr: 9, wins: 0 }
  ];
  const BEATS = { STRIKE: "SPIRIT", COUNTER: "STRIKE", GUARD: "COUNTER", SPIRIT: "GUARD" };
  const STANCES = ["STRIKE", "COUNTER", "GUARD", "SPIRIT"];
  let battle = null;

  const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const roll2d6 = () => (1 + Math.floor(Math.random() * 6)) + (1 + Math.floor(Math.random() * 6));
  function loadRoster() {
    try {
      const p = JSON.parse(localStorage.getItem(ROSTER_KEY) || "null");
      if (Array.isArray(p) && p.length) return p;
    } catch {}
    return PRESETS.map((x) => ({ ...x }));
  }
  const saveRoster = (list) => { try { localStorage.setItem(ROSTER_KEY, JSON.stringify(list.slice(0, 24))); } catch {} };
  const getActiveFighter = (state) => { const r = loadRoster(); return r.find((f) => f.id === state.activeFighterId) || r[0]; };

  function openRoster(state, saveFn, mountEl) {
    const roster = loadRoster(), active = getActiveFighter(state);
    mountEl.innerHTML = `
      <p style="color:#94a3b8;margin-bottom:10px;">Active Champion: <strong style="color:${esc(active.color)};">${esc(active.name)}</strong> (${esc(active.style)}) — POW ${active.pow} | SPD ${active.spd} | GRD ${active.grd} | SPR ${active.spr}</p>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:8px;margin-bottom:12px;">
        ${roster.map((f) => `
          <div style="padding:10px;border-radius:8px;border:1px solid ${f.id === active.id ? f.color : "#334155"};background:#0f172a;">
            <div style="display:flex;justify-content:space-between;"><strong style="color:${esc(f.color)};">${esc(f.name)}</strong><span style="font-size:0.74rem;color:#94a3b8;">Wins: ${f.wins || 0}</span></div>
            <div style="font-size:0.76rem;color:#cbd5e1;margin:3px 0;">${esc(f.style)}</div>
            <div style="font-size:0.74rem;color:#94a3b8;margin-bottom:6px;">POW ${f.pow} · SPD ${f.spd} · GRD ${f.grd} · SPR ${f.spr}</div>
            <button type="button" class="hud-btn" data-eq="${esc(f.id)}">${f.id === active.id ? "Equipped" : "Equip"}</button>
            <button type="button" class="hud-btn warn" data-sp="${esc(f.id)}">Spar</button>
          </div>`).join("")}
      </div>
      <form id="cf-form" style="padding:10px;border-radius:9px;border:1px solid #1e293b;background:#070d17;">
        <strong style="color:#38bdf8;display:block;margin-bottom:6px;">Forge Custom Fighter (32-Point Cap)</strong>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:6px;margin-bottom:6px;">
          <input id="cf-name" type="text" placeholder="Callsign" required style="padding:6px;border-radius:6px;border:1px solid #334155;background:#0f172a;color:#f8fafc;" />
          <select id="cf-style" style="padding:6px;border-radius:6px;border:1px solid #334155;background:#0f172a;color:#f8fafc;">
            <option value="Aries Rift Striker">Aries Rift Striker</option>
            <option value="Citadel Bastion">Citadel Bastion</option>
            <option value="Chaos Trickster">Chaos Trickster</option>
            <option value="Sanctuary Guardian">Sanctuary Guardian</option>
          </select>
          <input id="cf-color" type="color" value="#22d3ee" style="height:32px;width:100%;border:1px solid #334155;background:#0f172a;border-radius:6px;" />
        </div>
        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:8px;font-size:0.75rem;">
          <label>POW <input id="cf-pow" type="number" min="4" max="12" value="8" style="width:100%;padding:4px;background:#0f172a;color:#f8fafc;border:1px solid #334155;" /></label>
          <label>SPD <input id="cf-spd" type="number" min="4" max="12" value="8" style="width:100%;padding:4px;background:#0f172a;color:#f8fafc;border:1px solid #334155;" /></label>
          <label>GRD <input id="cf-grd" type="number" min="4" max="12" value="8" style="width:100%;padding:4px;background:#0f172a;color:#f8fafc;border:1px solid #334155;" /></label>
          <label>SPR <input id="cf-spr" type="number" min="4" max="12" value="8" style="width:100%;padding:4px;background:#0f172a;color:#f8fafc;border:1px solid #334155;" /></label>
        </div>
        <button type="submit" class="hud-btn">Save Custom Fighter</button>
      </form>`;
    mountEl.querySelectorAll("[data-eq]").forEach((b) => b.addEventListener("click", () => { state.activeFighterId = b.dataset.eq; saveFn(); openRoster(state, saveFn, mountEl); }));
    mountEl.querySelectorAll("[data-sp]").forEach((b) => b.addEventListener("click", () => { const opp = roster.find((f) => f.id === b.dataset.sp); startFight(state, saveFn, mountEl, opp); }));
    document.getElementById("cf-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const name = document.getElementById("cf-name").value.trim();
      if (!name) return;
      let pow = Math.max(4, Math.min(12, +document.getElementById("cf-pow").value || 8));
      let spd = Math.max(4, Math.min(12, +document.getElementById("cf-spd").value || 8));
      let grd = Math.max(4, Math.min(12, +document.getElementById("cf-grd").value || 8));
      let spr = Math.max(4, Math.min(12, +document.getElementById("cf-spr").value || 8));
      while (pow + spd + grd + spr > 32) { if (pow > 4) pow--; else if (spd > 4) spd--; else if (grd > 4) grd--; else if (spr > 4) spr--; }
      const id = name.toLowerCase().replace(/[^a-z0-9]+/g, "-") + "-" + Date.now().toString(36);
      const list = loadRoster();
      list.unshift({ id, name, style: document.getElementById("cf-style").value, color: document.getElementById("cf-color").value, pow, spd, grd, spr, wins: 0 });
      saveRoster(list); state.activeFighterId = id; saveFn(); openRoster(state, saveFn, mountEl);
    });
  }

  function startFight(state, saveFn, mountEl, customOpp) {
    if (window.WolfRadio) window.WolfRadio.setChannel("ARENA");
    const roster = loadRoster(), p1 = getActiveFighter(state);
    const p2 = customOpp && customOpp.id !== p1.id ? customOpp : roster.find((f) => f.id !== p1.id) || PRESETS[1];
    battle = { p1: { ...p1, hp: 100 + p1.grd * 5, maxHp: 100 + p1.grd * 5 }, p2: { ...p2, hp: 100 + p2.grd * 5, maxHp: 100 + p2.grd * 5 }, round: 1, over: false, log: [`Matrix engaged: ${p1.name} vs ${p2.name}.`] };
    renderFight(state, saveFn, mountEl);
  }

  function stepRound(stance, state, saveFn, mountEl) {
    if (!battle || battle.over) return;
    const ai = STANCES[Math.floor(Math.random() * 4)], r1 = roll2d6(), r2 = roll2d6();
    const b1 = BEATS[stance] === ai ? 8 : stance === ai ? 2 : 0, b2 = BEATS[ai] === stance ? 8 : stance === ai ? 2 : 0;
    const d2 = Math.max(6, r1 + battle.p1.pow + Math.floor(battle.p1.spd / 2) + b1 - Math.floor(battle.p2.grd * 0.7));
    const d1 = Math.max(6, r2 + battle.p2.pow + Math.floor(battle.p2.spd / 2) + b2 - Math.floor(battle.p1.grd * 0.7));
    battle.p2.hp = Math.max(0, battle.p2.hp - d2); battle.p1.hp = Math.max(0, battle.p1.hp - d1);
    battle.log.push(`R${battle.round}: ${battle.p1.name} [${stance} 2d6=${r1}] -> ${d2} dmg | ${battle.p2.name} [${ai} 2d6=${r2}] -> ${d1} dmg${b1 ? " [COUNTER!]" : ""}`);
    battle.round++;
    if (battle.p1.hp === 0 || battle.p2.hp === 0) {
      battle.over = true;
      if (battle.p2.hp === 0 && battle.p1.hp >= battle.p2.hp) {
        state.chips += 250; state.xp += 180 * state.xpMult; state.karma += 3;
        const r = loadRoster(), i = r.findIndex((f) => f.id === battle.p1.id);
        if (i >= 0) { r[i].wins = (r[i].wins || 0) + 1; saveRoster(r); }
        battle.log.push(`VICTORY! ${battle.p1.name} wins +250 Chips & +${180 * state.xpMult} XP!`);
      } else battle.log.push(`${battle.p2.name} takes the match!`);
      saveFn();
    }
    renderFight(state, saveFn, mountEl);
  }

  function renderFight(state, saveFn, mountEl) {
    mountEl.innerHTML = `
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px;">
        <div style="padding:9px;border-radius:8px;border:1px solid ${esc(battle.p1.color)};background:#0f172a;"><strong style="color:${esc(battle.p1.color)};">${esc(battle.p1.name)}</strong><div style="font-size:0.75rem;color:#94a3b8;">${esc(battle.p1.style)}</div><div style="font-weight:800;color:#6ee7b7;margin-top:4px;">HP: ${battle.p1.hp}/${battle.p1.maxHp}</div></div>
        <div style="padding:9px;border-radius:8px;border:1px solid ${esc(battle.p2.color)};background:#0f172a;"><strong style="color:${esc(battle.p2.color)};">${esc(battle.p2.name)}</strong><div style="font-size:0.75rem;color:#94a3b8;">${esc(battle.p2.style)}</div><div style="font-weight:800;color:#fca5a5;margin-top:4px;">HP: ${battle.p2.hp}/${battle.p2.maxHp}</div></div>
      </div>
      <div style="font-size:0.76rem;color:#93c5fd;margin-bottom:6px;">Matrix: <strong>Strike</strong> &gt; Spirit &gt; Guard &gt; Counter &gt; Strike</div>
      <div style="padding:8px;border-radius:8px;background:#070d17;border:1px solid #1e293b;font-size:0.8rem;margin-bottom:8px;">${battle.log.slice(-4).map((l) => `<div>&bull; ${esc(l)}</div>`).join("")}</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        ${battle.over
          ? `<button type="button" class="hud-btn" id="fm-re">Rematch</button><button type="button" class="hud-btn warn" id="fm-ro">Roster</button>`
          : `<button type="button" class="hud-btn" data-st="STRIKE">Strike</button><button type="button" class="hud-btn warn" data-st="COUNTER">Rift Counter</button><button type="button" class="hud-btn" data-st="GUARD">Guard</button><button type="button" class="hud-btn warn" data-st="SPIRIT">Spirit Surge</button>`}
      </div>`;
    mountEl.querySelectorAll("[data-st]").forEach((b) => b.addEventListener("click", () => stepRound(b.dataset.st, state, saveFn, mountEl)));
    const re = document.getElementById("fm-re"), ro = document.getElementById("fm-ro");
    if (re) re.addEventListener("click", () => startFight(state, saveFn, mountEl, battle.p2));
    if (ro) ro.addEventListener("click", () => openRoster(state, saveFn, mountEl));
  }

  return { openRoster, startFight, getActiveFighter };
})();
