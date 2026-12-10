// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
(function () {
  "use strict";

  const PALETTE = {
    bg: "#080b0e",
    grid: "#131b22",
    steel: "#4a6f8a",
    green: "#479c74",
    greenDark: "#2f6f52",
    gold: "#b59038",
    crimson: "#8c1d24",
    text: "#cdd9e5",
    muted: "#768390"
  };

  class WolfLabVectors {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.showVectors = true;
    }

    resize() {
      const rect = this.canvas.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      this.canvas.width = Math.max(300, Math.floor(rect.width * dpr));
      this.canvas.height = Math.max(260, Math.floor(rect.height * dpr));
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      this.width = rect.width;
      this.height = rect.height;
    }

    drawArrow(x1, y1, x2, y2, color, label) {
      const ctx = this.ctx;
      const dx = x2 - x1;
      const dy = y2 - y1;
      const len = Math.hypot(dx, dy);
      if (len < 4) return;

      const angle = Math.atan2(dy, dx);
      const head = 10;

      ctx.save();
      ctx.strokeStyle = color;
      ctx.fillStyle = color;
      ctx.lineWidth = 2.5;

      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(x2, y2);
      ctx.lineTo(x2 - head * Math.cos(angle - Math.PI / 6), y2 - head * Math.sin(angle - Math.PI / 6));
      ctx.lineTo(x2 - head * Math.cos(angle + Math.PI / 6), y2 - head * Math.sin(angle + Math.PI / 6));
      ctx.closePath();
      ctx.fill();

      if (label) {
        ctx.font = "12px 'JetBrainsMono Nerd Font', monospace";
        ctx.fillText(label, x2 + 8, y2 + 4);
      }
      ctx.restore();
    }

    render(integrator) {
      const ctx = this.ctx;
      const w = this.width;
      const h = this.height;
      const telem = integrator.getTelemetry();

      ctx.fillStyle = PALETTE.bg;
      ctx.fillRect(0, 0, w, h);

      // Metric grid (1m = scale px)
      const scale = Math.min(w / 10, h / 8);
      const originX = w * 0.5;
      const originY = h * 0.18;

      ctx.strokeStyle = PALETTE.grid;
      ctx.lineWidth = 1;
      for (let gx = originX % scale; gx < w; gx += scale) {
        ctx.beginPath();
        ctx.moveTo(gx, 0);
        ctx.lineTo(gx, h);
        ctx.stroke();
      }
      for (let gy = originY % scale; gy < h; gy += scale) {
        ctx.beginPath();
        ctx.moveTo(0, gy);
        ctx.lineTo(w, gy);
        ctx.stroke();
      }

      // Overhead beam
      ctx.strokeStyle = PALETTE.steel;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.moveTo(w * 0.12, originY);
      ctx.lineTo(w * 0.88, originY);
      ctx.stroke();

      const leftAx = originX - integrator.halfSpan * scale;
      const rightAx = originX + integrator.halfSpan * scale;
      const loadX = originX;
      const loadY = Math.min(h - 48, originY + integrator.state.y * scale);

      // Anchor shackles
      [leftAx, rightAx].forEach((ax) => {
        ctx.fillStyle = PALETTE.gold;
        ctx.beginPath();
        ctx.arc(ax, originY, 6, 0, Math.PI * 2);
        ctx.fill();
      });

      // Bridle legs
      let cableColor = PALETTE.green;
      if (telem.status === "YIELD_WARN") cableColor = PALETTE.gold;
      if (telem.status === "OVERLOAD") cableColor = PALETTE.crimson;

      ctx.save();
      ctx.strokeStyle = cableColor;
      ctx.lineWidth = 3;
      if (telem.snapped) {
        ctx.setLineDash([6, 6]);
        ctx.beginPath();
        ctx.moveTo(leftAx, originY);
        ctx.lineTo((leftAx + loadX) * 0.5, (originY + loadY) * 0.5 - 12);
        ctx.moveTo(rightAx, originY);
        ctx.lineTo((rightAx + loadX) * 0.5, (originY + loadY) * 0.5 - 12);
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.moveTo(leftAx, originY);
        ctx.lineTo(loadX, loadY);
        ctx.lineTo(rightAx, originY);
        ctx.stroke();
      }
      ctx.restore();

      // Suspended Load Block
      const boxW = 54;
      const boxH = 38;
      ctx.fillStyle = "#111921";
      ctx.strokeStyle = cableColor;
      ctx.lineWidth = 2;
      ctx.fillRect(loadX - boxW / 2, loadY, boxW, boxH);
      ctx.strokeRect(loadX - boxW / 2, loadY, boxW, boxH);

      ctx.fillStyle = PALETTE.text;
      ctx.font = "12px 'JetBrainsMono Nerd Font', monospace";
      ctx.textAlign = "center";
      ctx.fillText(`${integrator.mass}kg`, loadX, loadY + 23);
      ctx.textAlign = "left";

      // Free-Body Diagram Vectors
      if (this.showVectors) {
        const forceScale = 0.012; // px per Newton
        // Gravity vector (down)
        const wLen = Math.min(130, telem.weight * forceScale);
        this.drawArrow(
          loadX,
          loadY + boxH,
          loadX,
          loadY + boxH + wLen,
          PALETTE.steel,
          `Fg ${(telem.weight / 1000).toFixed(2)} kN`
        );

        // Tension vectors along legs
        if (!telem.snapped && isFinite(telem.liveTension)) {
          const tLen = Math.min(150, telem.liveTension * forceScale);
          const lAngle = Math.atan2(originY - loadY, leftAx - loadX);
          const rAngle = Math.atan2(originY - loadY, rightAx - loadX);

          this.drawArrow(
            loadX,
            loadY,
            loadX + Math.cos(lAngle) * tLen,
            loadY + Math.sin(lAngle) * tLen,
            cableColor,
            `T1 ${(telem.liveTension / 1000).toFixed(2)} kN`
          );
          this.drawArrow(
            loadX,
            loadY,
            loadX + Math.cos(rAngle) * tLen,
            loadY + Math.sin(rAngle) * tLen,
            cableColor,
            `T2 ${(telem.liveTension / 1000).toFixed(2)} kN`
          );
        }
      }

      // Apex angle arc readout
      ctx.fillStyle = PALETTE.muted;
      ctx.font = "12px 'JetBrainsMono Nerd Font', monospace";
      ctx.fillText(`APEX ANGLE: ${telem.apexAngleDeg.toFixed(1)} deg`, 14, h - 14);
    }
  }

  window.WolfLabVectors = WolfLabVectors;
})();
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
