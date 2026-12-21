const DEFAULT_WINDOW_MS = 45 * 60 * 1000;

export class TelemetryReplayController {
  constructor(options = {}) {
    this.windowMs = options.windowMs || DEFAULT_WINDOW_MS;
    this.frames = [];
    this.mode = options.initialMode || "REPLAY"; // "PAUSED" | "REPLAY" | "LIVE"
    this.cursor = 0;
    this.lastLockedUtc = null;
  }

  ingestSnapshot(snapshot, lockedUtc = new Date().toISOString()) {
    const ts = snapshot && snapshot.ts ? Date.parse(snapshot.ts) : Date.parse(lockedUtc);
    const safeTs = Number.isFinite(ts) ? ts : Date.now();
    const entry = {
      ts: safeTs,
      lockedUtc,
      data: snapshot
    };

    this.frames.push(entry);
    const cutoff = safeTs - this.windowMs;
    this.frames = this.frames.filter((f) => f.ts >= cutoff);

    if (this.mode === "LIVE") {
      this.cursor = Math.max(0, this.frames.length - 1);
      this.lastLockedUtc = lockedUtc;
    } else if (this.cursor >= this.frames.length) {
      this.cursor = Math.max(0, this.frames.length - 1);
    }

    return this.getReadout();
  }

  setMode(nextMode) {
    if (!["PAUSED", "REPLAY", "LIVE"].includes(nextMode)) {
      throw new Error(`Invalid playback mode: ${nextMode}`);
    }
    this.mode = nextMode;
    if (nextMode === "LIVE" && this.frames.length > 0) {
      this.cursor = this.frames.length - 1;
      this.lastLockedUtc = this.frames[this.cursor].lockedUtc;
    }
    return this.getReadout();
  }

  scrubTo(index) {
    if (this.frames.length === 0) return this.getReadout();
    const clamped = Math.max(0, Math.min(this.frames.length - 1, Number(index) || 0));
    this.mode = "REPLAY";
    this.cursor = clamped;
    return this.getReadout();
  }

  getReadout() {
    const total = this.frames.length;
    const active = total > 0 ? this.frames[this.cursor] : null;
    return {
      mode: this.mode,
      frameIndex: total > 0 ? this.cursor + 1 : 0,
      totalFrames: total,
      lastLockedUtc: this.lastLockedUtc || (active ? active.lockedUtc : null),
      activeFrame: active ? active.data : null
    };
  }
}
