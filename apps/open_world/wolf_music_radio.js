window.WolfRadio = (() => {
  let ac = null, master = null, analyser = null;
  let carrier = null, sub = null, fmOsc = null, fmGain = null, pulseTimer = null;
  let active = false, channel = "432HZ", volume = 0.08, step = 0;

  const CHANNELS = {
    "432HZ": { label: "432Hz Sanctuary", base: 432, sub: 108, fmFreq: 4, fmDepth: 0, tempoMs: 0 },
    "CHAOS": { label: "Chaos FM", base: 216, sub: 54, fmFreq: 7, fmDepth: 44, tempoMs: 280 },
    "ARENA": { label: "Arena Combat", base: 162, sub: 81, fmFreq: 12, fmDepth: 28, tempoMs: 210 }
  };

  const ARENA_NOTES = [162, 192, 216, 243, 216, 288, 243, 192];

  function ensureEngine() {
    if (ac) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    ac = new AC();
    master = ac.createGain();
    master.gain.value = 0;
    analyser = ac.createAnalyser();
    analyser.fftSize = 64;

    carrier = ac.createOscillator();
    carrier.type = "sine";
    carrier.frequency.value = 432;

    sub = ac.createOscillator();
    sub.type = "triangle";
    sub.frequency.value = 108;

    fmOsc = ac.createOscillator();
    fmOsc.type = "sawtooth";
    fmOsc.frequency.value = 4;

    fmGain = ac.createGain();
    fmGain.gain.value = 0;

    fmOsc.connect(fmGain);
    fmGain.connect(carrier.frequency);
    carrier.connect(master);
    sub.connect(master);
    master.connect(analyser);
    analyser.connect(ac.destination);

    carrier.start();
    sub.start();
    fmOsc.start();
  }

  function applyChannel() {
    if (!ac) return;
    const cfg = CHANNELS[channel] || CHANNELS["432HZ"];
    carrier.type = channel === "ARENA" ? "sawtooth" : "sine";
    carrier.frequency.setTargetAtTime(cfg.base, ac.currentTime, 0.05);
    sub.frequency.setTargetAtTime(cfg.sub, ac.currentTime, 0.05);
    fmOsc.frequency.setTargetAtTime(cfg.fmFreq, ac.currentTime, 0.05);
    fmGain.gain.setTargetAtTime(cfg.fmDepth, ac.currentTime, 0.05);

    if (pulseTimer) { clearInterval(pulseTimer); pulseTimer = null; }
    if (cfg.tempoMs > 0) {
      pulseTimer = setInterval(() => {
        if (!active || !ac) return;
        const note = ARENA_NOTES[step % ARENA_NOTES.length];
        step += 1;
        carrier.frequency.setTargetAtTime(channel === "ARENA" ? note : note * 1.5, ac.currentTime, 0.03);
      }, cfg.tempoMs);
    }
  }

  function toggle() {
    ensureEngine();
    if (ac.state === "suspended") ac.resume();
    active = !active;
    master.gain.setTargetAtTime(active ? volume : 0, ac.currentTime, 0.05);
    if (active) applyChannel();
    return active;
  }

  function setChannel(nextChan) {
    if (!CHANNELS[nextChan]) return;
    channel = nextChan;
    if (!active) toggle();
    else applyChannel();
  }

  function setVolume(val) {
    volume = Math.max(0, Math.min(0.25, Number(val) || 0.08));
    if (active && master && ac) {
      master.gain.setTargetAtTime(volume, ac.currentTime, 0.04);
    }
  }

  function drawVisualizer(canvas) {
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const w = canvas.width, h = canvas.height;
    ctx.fillStyle = "#020617";
    ctx.fillRect(0, 0, w, h);
    if (!analyser || !active) return;
    const bins = new Uint8Array(analyser.frequencyBinCount);
    analyser.getByteFrequencyData(bins);
    ctx.fillStyle = channel === "ARENA" ? "#f43f5e" : channel === "CHAOS" ? "#f59e0b" : "#38bdf8";
    const bars = Math.min(16, bins.length);
    const bw = Math.max(2, Math.floor(w / bars) - 1);
    for (let i = 0; i < bars; i++) {
      const bh = Math.max(2, (bins[i] / 255) * (h - 2));
      ctx.fillRect(i * (bw + 1), h - bh, bw, bh);
    }
  }

  return { toggle, setChannel, setVolume, drawVisualizer, isActive: () => active, getChannel: () => channel };
})();
