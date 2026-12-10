// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
(function () {
  "use strict";

  const G_STANDARD = 9.80665; // m/s^2 (SI standard gravity)

  class WolfLabIntegrator {
    constructor(config) {
      this.g = config.gravity ?? G_STANDARD;
      this.mass = config.mass ?? 500;           // kg
      this.halfSpan = config.halfSpan ?? 3.0;   // m (half distance between anchors)
      this.legLength = config.legLength ?? 3.5; // m (unstretched bridle leg length)
      this.stiffness = config.stiffness ?? 180000; // N/m (wire rope axial stiffness)
      this.damping = config.damping ?? 1400;    // N*s/m
      this.wll = config.wll ?? 5000;            // N (Working Load Limit per leg)
      this.timeScale = 1.0;
      this.paused = true;
      this.snapped = false;
      this.peakTension = 0;
      this.resetState();
    }

    resetState() {
      const minY = Math.max(0.25, Math.sqrt(Math.max(0.04, this.legLength * this.legLength - this.halfSpan * this.halfSpan)));
      this.state = {
        y: minY * 0.96, // slight initial slack for dynamic settle test
        vy: 0,
        t: 0
      };
      this.snapped = false;
      this.peakTension = 0;
    }

    setParams(params) {
      if (typeof params.mass === "number") this.mass = params.mass;
      if (typeof params.halfSpan === "number") this.halfSpan = params.halfSpan;
      if (typeof params.legLength === "number") this.legLength = params.legLength;
      if (typeof params.wll === "number") this.wll = params.wll;
      if (typeof params.gravity === "number") this.g = params.gravity;
      this.resetState();
    }

    computeForces(y, vy) {
      const L = Math.sqrt(this.halfSpan * this.halfSpan + y * y);
      const cosTheta = L > 1e-6 ? y / L : 1;
      const sinTheta = L > 1e-6 ? this.halfSpan / L : 0;
      const extension = Math.max(0, L - this.legLength);
      const tensionPerLeg = this.snapped ? 0 : this.stiffness * extension;
      const verticalLift = 2 * tensionPerLeg * cosTheta;
      const drag = this.damping * vy;
      const ay = this.g - (verticalLift + drag) / this.mass;
      return { L, cosTheta, sinTheta, tensionPerLeg, ay };
    }

    analyticalStatic() {
      const weight = this.mass * this.g;
      if (this.legLength <= this.halfSpan) {
        return { validGeometry: false, apexAngleDeg: 180, staticTension: Infinity, loadFactor: Infinity, weight };
      }
      const yGeom = Math.sqrt(this.legLength * this.legLength - this.halfSpan * this.halfSpan);
      const cosTheta = yGeom / this.legLength;
      const apexAngleDeg = (2 * Math.acos(cosTheta) * 180) / Math.PI;
      const staticTension = weight / (2 * cosTheta);
      const loadFactor = staticTension / weight;
      return { validGeometry: true, apexAngleDeg, staticTension, loadFactor, weight };
    }

    rk4Step(dt) {
      const s = this.state;
      const f1 = this.computeForces(s.y, s.vy);
      const k1y = s.vy;
      const k1v = f1.ay;

      const f2 = this.computeForces(s.y + 0.5 * dt * k1y, s.vy + 0.5 * dt * k1v);
      const k2y = s.vy + 0.5 * dt * k1v;
      const k2v = f2.ay;

      const f3 = this.computeForces(s.y + 0.5 * dt * k2y, s.vy + 0.5 * dt * k2v);
      const k3y = s.vy + 0.5 * dt * k2v;
      const k3v = f3.ay;

      const f4 = this.computeForces(s.y + dt * k3y, s.vy + dt * k3v);
      const k4y = s.vy + dt * k3v;
      const k4v = f4.ay;

      s.y += (dt / 6) * (k1y + 2 * k2y + 2 * k3y + k4y);
      s.vy += (dt / 6) * (k1v + 2 * k2v + 2 * k3v + k4v);
      s.t += dt;

      const current = this.computeForces(s.y, s.vy);
      if (current.tensionPerLeg > this.peakTension) {
        this.peakTension = current.tensionPerLeg;
      }
      if (!this.snapped && current.tensionPerLeg > this.wll) {
        this.snapped = true;
      }
    }

    step(frameDt) {
      if (this.paused) return;
      const scaledDt = Math.min(frameDt, 0.05) * this.timeScale;
      const substeps = 10;
      const h = scaledDt / substeps;
      for (let i = 0; i < substeps; i++) {
        this.rk4Step(h);
      }
    }

    getTelemetry() {
      const live = this.computeForces(this.state.y, this.state.vy);
      const theory = this.analyticalStatic();
      const ratio = live.tensionPerLeg / this.wll;
      let status = "SAFE";
      if (this.snapped || ratio > 1.0) status = "OVERLOAD";
      else if (ratio >= 0.8) status = "YIELD_WARN";

      return {
        time: this.state.t,
        y: this.state.y,
        vy: this.state.vy,
        liveTension: live.tensionPerLeg,
        peakTension: this.peakTension,
        staticTension: theory.staticTension,
        apexAngleDeg: theory.apexAngleDeg,
        loadFactor: theory.loadFactor,
        weight: theory.weight,
        wll: this.wll,
        utilizationPct: Math.min(999, ratio * 100),
        snapped: this.snapped,
        status
      };
    }
  }

  window.WolfLabIntegrator = WolfLabIntegrator;
})();
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
