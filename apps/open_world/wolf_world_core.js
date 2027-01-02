(() => {
  const canvas = document.getElementById("world-canvas");
  const ctx = canvas.getContext("2d");
  const resize = () => { canvas.width = window.innerWidth; canvas.height = window.innerHeight; };
  window.addEventListener("resize", resize);
  resize();

  const KEY = "wolf_citadel_open_world_v1";
  const saved = (() => { try { return JSON.parse(localStorage.getItem(KEY) || "{}"); } catch { return {}; } })();
  const state = {
    worldX: Number(saved.worldX) || 600, worldY: Number(saved.worldY) || 600,
    vx: 0, vy: 0, span: 1200, gridN: 3, mode: "STRIDE", dash: 0, glide: false,
    karma: Number.isFinite(saved.karma) ? saved.karma : 100,
    corruption: Number.isFinite(saved.corruption) ? saved.corruption : 0,
    chips: Number.isFinite(saved.chips) ? saved.chips : 2500,
    xp: Number.isFinite(saved.xp) ? saved.xp : 0, xpMult: 1, mentor: 0,
    retribution: false, chapters: Array.isArray(saved.chapters) ? saved.chapters : [1],
    phantoms: [], civilians: Array.from({ length: 12 }, (_, i) => ({ x: 350 + (i * 260) % 3000, y: 350 + (i * 390) % 3000, a: i })),
    modalOpen: false, toast: "Move near a glowing district node and press ENTER [E]"
  };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ worldX: Math.round(state.worldX), worldY: Math.round(state.worldY), karma: state.karma, corruption: state.corruption, chips: state.chips, xp: state.xp, chapters: state.chapters })); } catch {} };

  const VENUES = [
    { id: "CITADEL_CHESS", x: 600, y: 520, color: "#38bdf8", label: "Citadel 3D Chess & 6-Dice Arena" },
    { id: "POKER_LOUNGE", x: 1800, y: 560, color: "#f59e0b", label: "Live Texas Hold'em & Chaos Poker Lounge" },
    { id: "CARD_DICE_PIT", x: 3000, y: 600, color: "#a855f7", label: "Rift Card & Multi-Roll Dice Pit" },
    { id: "CODEX_SHRINE", x: 560, y: 1800, color: "#34d399", label: "Dreams of Chaos Codex Shrine" },
    { id: "RIFT_GATE", x: 1800, y: 1800, color: "#22d3ee", label: "Aries Dimensional Rift Gate" },
    { id: "REDEMPTION_SWITCH", x: 3000, y: 1800, color: "#f43f5e", label: "Redemption Switch (Purge Corruption)" },
    { id: "HALL_OF_HEROES", x: 3000, y: 3000, color: "#fde047", label: "Hall of Heroes Ascension Plinth" },
  { id: "POOL_HALL", x: 600, y: 1800, color: "#22c55e", label: "Pool Hall & 36 Chambers" }
  ];

  let ac = null, gain = null, fmGain = null, radioOn = false, fmOn = false;
  document.getElementById("btn-radio").addEventListener("click", (e) => {
    if (!ac) {
      ac = new (window.AudioContext || window.webkitAudioContext)();
      gain = ac.createGain(); gain.gain.value = 0.07;
      const o1 = ac.createOscillator(); o1.type = "sine"; o1.frequency.value = 432;
      const o2 = ac.createOscillator(); o2.type = "triangle"; o2.frequency.value = 108;
      const fm = ac.createOscillator(); fm.type = "sawtooth"; fm.frequency.value = 6;
      fmGain = ac.createGain(); fmGain.gain.value = 0;
      fm.connect(fmGain); fmGain.connect(o1.frequency);
      o1.connect(gain); o2.connect(gain); gain.connect(ac.destination);
      o1.start(); o2.start(); fm.start();
    }
    if (ac.state === "suspended") ac.resume();
    radioOn = !radioOn;
    gain.gain.setTargetAtTime(radioOn ? 0.07 : 0, ac.currentTime, 0.04);
    e.target.textContent = radioOn ? "432Hz Radio: ON" : "432Hz Radio: OFF";
  });
  document.getElementById("btn-chaos-fm").addEventListener("click", (e) => {
    if (!radioOn) document.getElementById("btn-radio").click();
    fmOn = !fmOn;
    if (fmGain && ac) fmGain.gain.setTargetAtTime(fmOn ? 46 : 0, ac.currentTime, 0.04);
    e.target.textContent = fmOn ? "FM Chaos: ON" : "FM Chaos";
  });

  const keys = {};
  const joy = { active: false, dx: 0, dy: 0 };
  const pad = document.getElementById("touch-pad"), nub = document.getElementById("touch-nub");
  const moveJoy = (cx, cy) => {
    const r = pad.getBoundingClientRect();
    let dx = cx - (r.left + r.width / 2), dy = cy - (r.top + r.height / 2);
    const d = Math.hypot(dx, dy);
    if (d > 42) { dx = (dx / d) * 42; dy = (dy / d) * 42; }
    nub.style.left = `${42 + dx}px`; nub.style.top = `${42 + dy}px`;
    joy.dx = dx / 42; joy.dy = dy / 42;
  };
  pad.addEventListener("pointerdown", (e) => { joy.active = true; pad.setPointerCapture(e.pointerId); moveJoy(e.clientX, e.clientY); });
  pad.addEventListener("pointermove", (e) => { if (joy.active) moveJoy(e.clientX, e.clientY); });
  pad.addEventListener("pointerup", () => { joy.active = false; joy.dx = 0; joy.dy = 0; nub.style.left = "42px"; nub.style.top = "42px"; });

  const dash = () => { if (state.dash <= 0) { state.dash = 0.24; state.toast = "Momentum Air-Dash!"; } };
  const wingman = () => { state.mentor = 25; state.xpMult = 5; state.xp += 150; state.toast = "Veteran Wingman Active (5x XP Surge)!"; save(); };
  document.getElementById("btn-dash").addEventListener("click", dash);
  document.getElementById("btn-glide").addEventListener("click", () => { state.glide = !state.glide; state.toast = state.glide ? "Void Glide Engaged" : "Grounded Stride"; });
  document.getElementById("btn-mentor").addEventListener("click", wingman);

  const modal = document.getElementById("modal-backdrop"), mTitle = document.getElementById("modal-title"), mBody = document.getElementById("modal-body");
  const closeModal = () => { modal.style.display = "none"; state.modalOpen = false; };
  document.getElementById("btn-close-modal").addEventListener("click", closeModal);

  const nearVenue = () => VENUES.find((v) => Math.hypot(state.worldX - v.x, state.worldY - v.y) < 145) || null;
  function enterVenue() {
    const v = nearVenue();
    if (!v) { state.toast = "Move closer to a glowing district node."; return; }
    state.modalOpen = true; mTitle.textContent = v.label; modal.style.display = "block";
    if (v.id === "POKER_LOUNGE") { window.WolfPoker.deal(state, save, mBody); return; }
  if (v.id === "POOL_HALL") { if (window.WolfWorldAddons && typeof window.WolfWorldAddons.renderPoolHall === "function") { window.WolfWorldAddons.renderPoolHall(state, save, mBody); } else { const d20 = 1 + Math.floor(Math.random() * 20); mBody.innerHTML = `<p>Pool Hall &amp; 36 Chambers — AD&amp;D Check d20=${d20}</p>`; } return; }
    if (v.id === "CITADEL_CHESS") {
      mBody.innerHTML = `<p style="margin-bottom:10px;">Launch 3D Citadel Chess or roll a 6-Dice Tactical Clash.</p><a href="/apps/citadel/index.html" class="hud-btn" style="text-decoration:none;margin-right:8px;">Open 3D Citadel Chess</a><button type="button" id="b-clash" class="hud-btn warn">Roll 6-Dice Clash</button><p id="out-clash" style="margin-top:10px;color:#6ee7b7;"></p>`;
      document.getElementById("b-clash").addEventListener("click", () => {
        const rolls = Array.from({ length: 6 }, () => 1 + Math.floor(Math.random() * 6));
        const sum = rolls.reduce((a, b) => a + b, 0);
        state.xp += sum * 15 * state.xpMult; state.karma += 5; save();
        document.getElementById("out-clash").textContent = `Rolled [${rolls.join(", ")}] = ${sum} -> +${sum * 15 * state.xpMult} XP`;
      });
    } else if (v.id === "CARD_DICE_PIT") {
      mBody.innerHTML = `<p style="margin-bottom:10px;">Wager 150 Chips in a Card &amp; Dice Clash.</p><button type="button" id="b-duel" class="hud-btn">Draw Relic &amp; Roll</button><p id="out-duel" style="margin-top:10px;color:#fde047;"></p>`;
      document.getElementById("b-duel").addEventListener("click", () => {
        const atk = (2 + Math.floor(Math.random() * 11)) * 120, foe = (2 + Math.floor(Math.random() * 11)) * 110;
        if (atk >= foe) { state.chips += 300; document.getElementById("out-duel").textContent = `Victory (${atk} vs ${foe})! +300 Chips`; }
        else { state.chips = Math.max(0, state.chips - 150); document.getElementById("out-duel").textContent = `Defeat (${atk} vs ${foe}). -150 Chips`; }
        save();
      });
    } else if (v.id === "CODEX_SHRINE") {
      const next = state.chapters.length + 1;
      if (next <= 36 && !state.chapters.includes(next)) { state.chapters.push(next); state.karma += 10; save(); }
      mBody.innerHTML = `<p style="color:#6ee7b7;font-weight:700;margin-bottom:8px;">Supreme Law: All life is paramount.</p><p>Unlocked <em>Dreams of Chaos</em> Chapters: <strong>${state.chapters.join(", ")}</strong> / 36.</p>`;
    } else if (v.id === "RIFT_GATE") {
      state.worldX = 600; state.worldY = 600; save();
      mBody.innerHTML = `<p style="color:#22d3ee;">Rift stabilized — rebased cleanly to S_00_00 Citadel Core.</p>`;
    } else if (v.id === "REDEMPTION_SWITCH") {
      state.corruption = 0; state.retribution = false; state.phantoms = []; state.karma = Math.max(100, state.karma); save();
      mBody.innerHTML = `<p style="color:#34d399;font-weight:700;">Redemption Switch Activated! Corruption purged and Light alignment restored.</p>`;
    } else if (v.id === "HALL_OF_HEROES") {
      mBody.innerHTML = `<p style="margin-bottom:10px;">XP: <strong>${state.xp}</strong> | Karma: <strong>${state.karma}</strong></p><button type="button" id="b-dark" class="hud-btn danger">Test Retribution Gauntlet</button>`;
      document.getElementById("b-dark").addEventListener("click", () => {
        state.corruption = 100; state.retribution = true;
        state.phantoms = Array.from({ length: 6 }, (_, i) => ({ x: state.worldX + (i - 3) * 90, y: state.worldY - 170 }));
        closeModal(); state.toast = "RETRIBUTION GAUNTLET! Reach the Redemption Switch (S_02_01)!";
      });
    }
  }

  document.getElementById("btn-interact").addEventListener("click", enterVenue);
  window.addEventListener("keydown", (e) => {
    keys[e.code] = true;
    if (e.code === "ShiftLeft" || e.code === "ShiftRight") dash();
    if (e.code === "Space") state.glide = !state.glide;
    if (e.code === "KeyE") enterVenue();
    if (e.code === "KeyV") wingman();
    if (e.code === "Escape") closeModal();
  });
  window.addEventListener("keyup", (e) => { keys[e.code] = false; });

  let last = performance.now();
  function tick(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (state.mentor > 0) { state.mentor -= dt; if (state.mentor <= 0) state.xpMult = 1; }
    if (state.dash > 0) { state.dash -= dt; state.mode = "MOMENTUM DASH"; }
    else state.mode = state.glide ? "VOID GLIDE" : "STRIDE";

    if (!state.modalOpen) {
      let ix = (keys["KeyD"] || keys["ArrowRight"] ? 1 : 0) - (keys["KeyA"] || keys["ArrowLeft"] ? 1 : 0) + (joy.active ? joy.dx : 0);
      let iy = (keys["KeyS"] || keys["ArrowDown"] ? 1 : 0) - (keys["KeyW"] || keys["ArrowUp"] ? 1 : 0) + (joy.active ? joy.dy : 0);
      if (state.retribution) { ix = -ix; iy = -iy; }
      const m = Math.hypot(ix, iy); if (m > 1) { ix /= m; iy /= m; }
      const spd = state.dash > 0 ? 780 : state.glide ? 470 : 320;
      const damp = state.glide ? 0.94 : 0.78;
      state.vx = state.vx * damp + ix * spd * (1 - damp);
      state.vy = state.vy * damp + iy * spd * (1 - damp);
      state.worldX = Math.max(40, Math.min(3560, state.worldX + state.vx * dt));
      state.worldY = Math.max(40, Math.min(3560, state.worldY + state.vy * dt));
      for (const p of state.phantoms) {
        const dx = state.worldX - p.x, dy = state.worldY - p.y, d = Math.hypot(dx, dy) || 1;
        p.x += (dx / d) * 185 * dt; p.y += (dy / d) * 185 * dt;
      }
    }

    const w = canvas.width, h = canvas.height, camX = state.worldX - w / 2, camY = state.worldY - h / 2;
    ctx.fillStyle = state.retribution ? "#16070c" : "#05080f"; ctx.fillRect(0, 0, w, h);
    for (let sx = 0; sx < 3; sx++) for (let sy = 0; sy < 3; sy++) {
      ctx.strokeStyle = "rgba(56,189,248,0.22)"; ctx.strokeRect(sx * 1200 - camX, sy * 1200 - camY, 1200, 1200);
      ctx.fillStyle = "rgba(148,163,184,0.3)"; ctx.font = "bold 13px system-ui";
      ctx.fillText(`SECTOR S_0${sx}_0${sy}`, sx * 1200 - camX + 16, sy * 1200 - camY + 24);
    }
    for (const v of VENUES) {
      ctx.beginPath(); ctx.arc(v.x - camX, v.y - camY, 56, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(15,23,42,0.88)"; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = v.color; ctx.stroke();
      ctx.fillStyle = v.color; ctx.font = "bold 12px system-ui"; ctx.textAlign = "center";
      ctx.fillText(v.label, v.x - camX, v.y - camY - 64);
    }
    for (const c of state.civilians) {
      ctx.beginPath(); ctx.arc(c.x - camX, c.y - camY, 9, 0, Math.PI * 2); ctx.fillStyle = "#34d399"; ctx.fill();
    }
    for (const p of state.phantoms) {
      ctx.beginPath(); ctx.arc(p.x - camX, p.y - camY, 12, 0, Math.PI * 2); ctx.fillStyle = "#ef4444"; ctx.fill();
    }
    ctx.beginPath(); ctx.arc(w / 2, h / 2, 15, 0, Math.PI * 2);
    ctx.fillStyle = state.dash > 0 ? "#22d3ee" : "#f8fafc"; ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = "#38bdf8"; ctx.stroke();

    const sx = Math.min(2, Math.floor(state.worldX / 1200)), sy = Math.min(2, Math.floor(state.worldY / 1200));
    document.getElementById("hud-sector").textContent = `S_0${sx}_0${sy} (${Math.round(state.worldX)}, ${Math.round(state.worldY)})`;
    document.getElementById("hud-mode").textContent = `MODE: ${state.mode}`;
    document.getElementById("hud-stats").textContent = `Karma: +${state.karma} | Chips: ${state.chips.toLocaleString()} | XP: ${state.xp} (${state.xpMult}x)`;
    const near = nearVenue();
    document.getElementById("hud-prompt").textContent = near ? `PRESS ENTER [E] -> ${near.label}` : state.toast;
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
