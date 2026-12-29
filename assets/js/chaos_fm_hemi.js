// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
export function createChaosHemiDeck({
  ackEl,
  toggleBtn,
  statusText,
  bassSlider,
  bassVal,
  overtoneEl,
  highBandEl,
  offsetButtons,
}) {
  let ctx = null, master = null, oscL = null, oscR = null, osc432 = null, oscHi = null;
  let offsetHz = 7.83;
  let running = false;

  const syncFreqs = () => {
    if (!oscL || !oscR || !ctx) return;
    const base = parseFloat(bassSlider.value);
    oscL.frequency.setTargetAtTime(base, ctx.currentTime, 0.05);
    oscR.frequency.setTargetAtTime(base + offsetHz, ctx.currentTime, 0.05);
  };

  offsetButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      offsetHz = parseFloat(btn.dataset.hz);
      offsetButtons.forEach((b) =>
        b.setAttribute("aria-pressed", b === btn ? "true" : "false")
      );
      syncFreqs();
    });
  });

  bassSlider.addEventListener("input", () => {
    bassVal.textContent = bassSlider.value;
    syncFreqs();
  });

  function stopDeck() {
    for (const osc of [oscL, oscR, osc432, oscHi]) {
      if (osc) {
        try { osc.stop(); } catch (_) {}
        try { osc.disconnect(); } catch (_) {}
      }
    }
    oscL = oscR = osc432 = oscHi = null;
    if (ctx) {
      try { ctx.close(); } catch (_) {}
      ctx = null;
    }
    master = null;
    running = false;
    toggleBtn.textContent = "Start Chaos Hemi";
    statusText.textContent = "Stopped (Chaos FM Offline)";
  }

  toggleBtn.addEventListener("click", () => {
    if (running) return stopDeck();
    if (!ackEl.checked) {
      statusText.textContent = "Confirm the safety & distortion advisory first.";
      ackEl.focus();
      return;
    }
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    ctx = new AudioCtx();
    master = ctx.createGain();
    master.gain.value = 0.14;
    master.connect(ctx.destination);

    const merger = ctx.createChannelMerger(2);
    const base = parseFloat(bassSlider.value);

    oscL = ctx.createOscillator(); oscL.type = "sine"; oscL.frequency.value = base;
    oscR = ctx.createOscillator(); oscR.type = "sine"; oscR.frequency.value = base + offsetHz;

    const gL = ctx.createGain(); gL.gain.value = 0.5;
    const gR = ctx.createGain(); gR.gain.value = 0.5;
    oscL.connect(gL).connect(merger, 0, 0);
    oscR.connect(gR).connect(merger, 0, 1);
    merger.connect(master);

    if (overtoneEl.checked) {
      osc432 = ctx.createOscillator(); osc432.type = "triangle"; osc432.frequency.value = 432;
      const g432 = ctx.createGain(); g432.gain.value = 0.08;
      osc432.connect(g432).connect(master);
      osc432.start();
    }
    if (highBandEl.checked) {
      oscHi = ctx.createOscillator(); oscHi.type = "sine"; oscHi.frequency.value = 1296;
      const gHi = ctx.createGain(); gHi.gain.value = 0.04;
      oscHi.connect(gHi).connect(master);
      oscHi.start();
    }

    oscL.start(); oscR.start();
    running = true;
    toggleBtn.textContent = "Stop Chaos Hemi";
    statusText.textContent = `Active — ${base} Hz / +${offsetHz} Hz binaural`;
  });

  return { stopDeck, isRunning: () => running };
}
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
