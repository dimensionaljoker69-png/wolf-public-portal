export function createSkyDepthRig(layers, opts = {}) {
  const damping = opts.damping ?? 0.12;
  const gustStrength = opts.gustStrength ?? 0.035;
  const state = {
    velX: 0, velY: 0,
    targetX: 0, targetY: 0,
    curX: 0, curY: 0,
    gustPhase: 0,
  };

  function pushVelocity(dx, dy) {
    state.velX += dx;
    state.velY += dy;
  }

  function step(dt, elapsedSec) {
    const clampedDt = Math.min(dt, 0.05);
    state.targetX += state.velX * clampedDt;
    state.targetY += state.velY * clampedDt;
    state.velX *= Math.pow(0.08, clampedDt);
    state.velY *= Math.pow(0.08, clampedDt);

    state.curX += (state.targetX - state.curX) * Math.min(1, damping * (clampedDt * 60));
    state.curY += (state.targetY - state.curY) * Math.min(1, damping * (clampedDt * 60));

    for (const layer of layers) {
      const parallax = layer.depthScale ?? 1.0;
      layer.x = state.curX * parallax;
      layer.y = state.curY * parallax;
    }

    state.gustPhase += clampedDt * 1.15;
    const gust =
      Math.sin(elapsedSec * 0.7) * 0.6 +
      Math.sin(elapsedSec * 1.9 + state.gustPhase) * 0.4;

    return {
      swayAngle: gust * gustStrength,
      driftX: Math.cos(elapsedSec * 0.35) * 4,
      driftY: Math.sin(elapsedSec * 0.5) * 3,
    };
  }

  return { pushVelocity, step, state };
}
