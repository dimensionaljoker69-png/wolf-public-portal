// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
(() => {
  "use strict";

  const PALETTE = {
    bg: "#0c1413",
    panel: "#132220",
    border: "#25413b",
    ink: "#d7e3de",
    muted: "#93aba4",
    forest: "#2d6a5a",
    blue: "#34627d",
    crimson: "#742b2b",
  };

  const PRESETS = {
    focus: { label: "Focus / 10Hz Alpha", baseHz: 110, beatHz: 10 },
    deep: { label: "Bedtime / 4Hz Theta", baseHz: 110, beatHz: 4 },
    warrior: { label: "432Hz / 7.83Hz Schumann", baseHz: 432, beatHz: 7.83 },
  };

  class ChaosFMDJEngine {
    constructor() {
      this.ctx = null;
      this.master = null;
      this.hemiGain = null;
      this.oscLeft = null;
      this.oscRight = null;
      this.deckA = { audio: new Audio(), source: null, filter: null, gain: null };
      this.deckB = { audio: new Audio(), source: null, filter: null, gain: null };
      this.state = {
        preset: "warrior",
        hemiOn: false,
        baseHz: 432,
        beatHz: 7.83,
        crossfade: 0,
        volume: 0.65,
        filterHz: 4200,
      };
      [this.deckA.audio, this.deckB.audio].forEach((el) => {
        el.crossOrigin = "anonymous";
        el.preload = "metadata";
      });
    }

    ensureContext() {
      if (this.ctx) return;
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AudioCtx();
      this.master = this.ctx.createGain();
      this.master.gain.value = this.state.volume;
      this.master.connect(this.ctx.destination);

      const merger = this.ctx.createChannelMerger(2);
      this.hemiGain = this.ctx.createGain();
      this.hemiGain.gain.value = 0.0001;

      this.oscLeft = this.ctx.createOscillator();
      this.oscRight = this.ctx.createOscillator();
      this.oscLeft.type = "sine";
      this.oscRight.type = "sine";
      this.tuneHemi();

      this.oscLeft.connect(merger, 0, 0);
      this.oscRight.connect(merger, 0, 1);
      merger.connect(this.hemiGain);
      this.hemiGain.connect(this.master);

      this.oscLeft.start();
      this.oscRight.start();

      this.wireDeck(this.deckA, -1);
      this.wireDeck(this.deckB, 1);
      this.applyCrossfade(this.state.crossfade);
    }

    wireDeck(deck, side) {
      if (deck.source) return;
      try {
        deck.source = this.ctx.createMediaElementSource(deck.audio);
        deck.filter = this.ctx.createBiquadFilter();
        deck.filter.type = "lowpass";
        deck.filter.frequency.value = this.state.filterHz;
        deck.gain = this.ctx.createGain();
        deck.gain.gain.value = side < 0 ? 1 : 0;

        deck.source.connect(deck.filter);
        deck.filter.connect(deck.gain);
        deck.gain.connect(this.master);
      } catch {
        // Ignore if already bound
      }
    }

    tuneHemi() {
      if (!this.ctx || !this.oscLeft || !this.oscRight) return;
      const now = this.ctx.currentTime;
      const half = this.state.beatHz / 2;
      this.oscLeft.frequency.setTargetAtTime(Math.max(40, this.state.baseHz - half), now, 0.05);
      this.oscRight.frequency.setTargetAtTime(Math.max(40, this.state.baseHz + half), now, 0.05);
    }

    setPreset(key) {
      const p = PRESETS[key];
      if (!p) return;
      this.state.preset = key;
      this.state.baseHz = p.baseHz;
      this.state.beatHz = p.beatHz;
      this.tuneHemi();
    }

    setHemi(enabled) {
      this.ensureContext();
      if (this.ctx.state === "suspended") this.ctx.resume();
      this.state.hemiOn = Boolean(enabled);
      this.hemiGain.gain.setTargetAtTime(this.state.hemiOn ? 0.16 : 0.0001, this.ctx.currentTime, 0.08);
    }

    applyCrossfade(val) {
      const clamped = Math.max(-1, Math.min(1, Number(val) || 0));
      this.state.crossfade = clamped;
      const t = (clamped + 1) / 2;
      if (this.deckA.gain && this.ctx) {
        this.deckA.gain.gain.setTargetAtTime(Math.cos(t * Math.PI * 0.5), this.ctx.currentTime, 0.03);
      }
      if (this.deckB.gain && this.ctx) {
        this.deckB.gain.gain.setTargetAtTime(Math.sin(t * Math.PI * 0.5), this.ctx.currentTime, 0.03);
      }
    }

    setFilterHz(hz) {
      this.state.filterHz = Math.max(180, Math.min(14000, Number(hz) || 4200));
      [this.deckA, this.deckB].forEach((d) => {
        if (d.filter && this.ctx) {
          d.filter.frequency.setTargetAtTime(this.state.filterHz, this.ctx.currentTime, 0.04);
        }
      });
    }

    setVolume(vol) {
      this.state.volume = Math.max(0, Math.min(1, Number(vol) || 0));
      if (this.master && this.ctx) {
        this.master.gain.setTargetAtTime(this.state.volume, this.ctx.currentTime, 0.04);
      }
    }

    loadDeck(slot, url) {
      const deck = slot === "B" ? this.deckB : this.deckA;
      if (!url) return;
      deck.audio.src = url;
    }

    async toggleDeck(slot) {
      this.ensureContext();
      if (this.ctx.state === "suspended") await this.ctx.resume();
      const deck = slot === "B" ? this.deckB : this.deckA;
      if (deck.audio.paused) {
        try {
          await deck.audio.play();
          return true;
        } catch {
          return false;
        }
      }
      deck.audio.pause();
      return false;
    }
  }

  function mountUI(engine) {
    const host = document.getElementById("chaos-fm-deck") || document.querySelector("[data-chaos-fm]");
    if (!host) return;

    host.innerHTML = `
      <div style="background:${PALETTE.bg};color:${PALETTE.ink};border:1px solid ${PALETTE.border};border-radius:12px;padding:16px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
          <strong>CHAOS FM // DUAL-DECK + HEMI-SYNC</strong>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <select data-preset style="background:${PALETTE.panel};color:${PALETTE.ink};border:1px solid ${PALETTE.border};border-radius:6px;padding:6px 8px;">
              <option value="warrior">432Hz / 7.83Hz Schumann</option>
              <option value="focus">110Hz / 10Hz Alpha</option>
              <option value="deep">110Hz / 4Hz Theta (Bed)</option>
            </select>
            <button type="button" data-action="hemi" style="background:${PALETTE.blue};color:${PALETTE.ink};border:1px solid ${PALETTE.border};padding:6px 10px;border-radius:6px;cursor:pointer;">Hemi: OFF</button>
          </div>
        </div>
        <div style="background:rgba(116,43,43,0.22);border:1px solid ${PALETTE.crimson};border-radius:8px;padding:8px 10px;font-size:12px;color:${PALETTE.ink};margin-bottom:12px;">
          Advisory: Stereo binaural tones require headphones. Avoid distortion/clipping and do not use Hemi-Sync while driving or operating heavy equipment.
        </div>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-bottom:12px;">
          <div style="background:${PALETTE.panel};border:1px solid ${PALETTE.border};border-radius:8px;padding:10px;">
            <div style="font-size:12px;color:${PALETTE.muted};margin-bottom:6px;">DECK A</div>
            <input type="text" data-url="A" placeholder="Stream or MP3/OGG URL" style="width:100%;box-sizing:border-box;margin-bottom:6px;padding:6px;background:#0a1110;color:${PALETTE.ink};border:1px solid ${PALETTE.border};border-radius:4px;">
            <button type="button" data-play="A" style="background:${PALETTE.forest};color:${PALETTE.ink};border:none;padding:6px 12px;border-radius:4px;cursor:pointer;">Play / Pause A</button>
          </div>
          <div style="background:${PALETTE.panel};border:1px solid ${PALETTE.border};border-radius:8px;padding:10px;">
            <div style="font-size:12px;color:${PALETTE.muted};margin-bottom:6px;">DECK B</div>
            <input type="text" data-url="B" placeholder="Stream or MP3/OGG URL" style="width:100%;box-sizing:border-box;margin-bottom:6px;padding:6px;background:#0a1110;color:${PALETTE.ink};border:1px solid ${PALETTE.border};border-radius:4px;">
            <button type="button" data-play="B" style="background:${PALETTE.crimson};color:${PALETTE.ink};border:none;padding:6px 12px;border-radius:4px;cursor:pointer;">Play / Pause B</button>
          </div>
        </div>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;font-size:12px;">
          <label>Crossfade (A ↔ B) <input type="range" min="-1" max="1" step="0.02" value="0" data-xfade style="width:100%;"></label>
          <label>LP Filter (Hz) <input type="range" min="250" max="10000" step="50" value="4200" data-filter style="width:100%;"></label>
          <label>Master Gain <input type="range" min="0" max="1" step="0.02" value="0.65" data-vol style="width:100%;"></label>
        </div>
      </div>
    `;

    host.querySelector("[data-preset]")?.addEventListener("change", (e) => engine.setPreset(e.target.value));
    const hemiBtn = host.querySelector('[data-action="hemi"]');
    hemiBtn?.addEventListener("click", () => {
      engine.setHemi(!engine.state.hemiOn);
      hemiBtn.textContent = engine.state.hemiOn ? "Hemi: ON" : "Hemi: OFF";
    });
    ["A", "B"].forEach((slot) => {
      const input = host.querySelector(`[data-url="${slot}"]`);
      const btn = host.querySelector(`[data-play="${slot}"]`);
      input?.addEventListener("change", () => engine.loadDeck(slot, input.value.trim()));
      btn?.addEventListener("click", async () => {
        if (input?.value.trim()) engine.loadDeck(slot, input.value.trim());
        const playing = await engine.toggleDeck(slot);
        btn.textContent = playing ? `Pause ${slot}` : `Play ${slot}`;
      });
    });
    host.querySelector("[data-xfade]")?.addEventListener("input", (e) => engine.applyCrossfade(e.target.value));
    host.querySelector("[data-filter]")?.addEventListener("input", (e) => engine.setFilterHz(e.target.value));
    host.querySelector("[data-vol]")?.addEventListener("input", (e) => engine.setVolume(e.target.value));
  }

  const engine = new ChaosFMDJEngine();
  window.WolfChaosFM = engine;
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => mountUI(engine));
  } else {
    mountUI(engine);
  }
})();
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
