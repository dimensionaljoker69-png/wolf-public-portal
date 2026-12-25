(function () {
  function getBackSide() {
    if (window.THREE && typeof window.THREE.BackSide === "number") {
      return window.THREE.BackSide;
    }
    return 1;
  }

  function applyDomeInversion() {
    const cam = window.camera;
    const ctrl = window.controls;
    const dome = window.domeMesh || window.skyDome || window.celestialDome;

    if (dome && dome.scale && typeof dome.scale.set === "function") {
      dome.scale.set(-1, 1, 1);
      if (dome.material) {
        dome.material.side = getBackSide();
        dome.material.needsUpdate = true;
      }
    }

    if (cam && cam.position && typeof cam.position.set === "function") {
      cam.position.set(0, 0, 0.01);
      cam.fov = 70;
      if (typeof cam.updateProjectionMatrix === "function") {
        cam.updateProjectionMatrix();
      }
    }

    if (ctrl) {
      ctrl.enablePan = false;
      ctrl.minDistance = 0.01;
      ctrl.maxDistance = 0.01;
      ctrl.rotateSpeed = -0.45;
      if (typeof ctrl.update === "function") {
        ctrl.update();
      }
    }
  }

  function loadTelemetry(drawer) {
    if (window.wolfTelemetryData) {
      drawer.textContent =
        typeof window.wolfTelemetryData === "string"
          ? window.wolfTelemetryData
          : JSON.stringify(window.wolfTelemetryData, null, 2);
      return;
    }

    if (window.location.protocol === "file:") {
      drawer.textContent = "Offline mode: no inline telemetry payload attached.";
      return;
    }

    fetch("./telemetry.json", { cache: "no-store" })
      .then(function (r) {
        return r.ok ? r.text() : "No telemetry.json loaded.";
      })
      .then(function (t) {
        drawer.textContent = t;
      })
      .catch(function () {
        drawer.textContent = "Telemetry fetch unavailable offline.";
      });
  }

  function mountHud() {
    if (document.getElementById("wolf-sky-hud")) return;

    const hud = document.createElement("div");
    hud.id = "wolf-sky-hud";
    hud.className = "wolf-sky-hud";
    hud.setAttribute("role", "region");
    hud.setAttribute("aria-label", "Sky Sentinel Controls");

    hud.innerHTML =
      '<p class="wolf-sky-summary">' +
      'Interior dome view: looking outward from ground level. Tap below for raw telemetry.' +
      '</p>' +
      '<div class="wolf-sky-actions">' +
      '<button type="button" class="wolf-sky-btn" id="wolf-reset-view">Center Horizon</button>' +
      '<button type="button" class="wolf-sky-btn" id="wolf-toggle-feed" aria-expanded="false">Raw Telemetry</button>' +
      '</div>' +
      '<pre class="wolf-sky-drawer" id="wolf-sky-feed"></pre>';

    document.body.appendChild(hud);

    const drawer = document.getElementById("wolf-sky-feed");
    const toggleBtn = document.getElementById("wolf-toggle-feed");
    const resetBtn = document.getElementById("wolf-reset-view");

    toggleBtn.addEventListener("click", function () {
      const open = drawer.classList.toggle("is-open");
      toggleBtn.setAttribute("aria-expanded", String(open));
      toggleBtn.textContent = open ? "Hide Telemetry" : "Raw Telemetry";
      if (open && !drawer.textContent.trim()) {
        loadTelemetry(drawer);
      }
    });

    resetBtn.addEventListener("click", function () {
      applyDomeInversion();
      if (window.camera && typeof window.camera.lookAt === "function") {
        window.camera.lookAt(0, 0.15, -1);
      }
      if (window.controls && typeof window.controls.update === "function") {
        window.controls.update();
      }
    });
  }

  function init() {
    applyDomeInversion();
    mountHud();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();

/* WOLF_SKY_AUTO_ZOOM */
window.__WOLF_SKY_CONFIG = Object.assign({autoZoom:true,gridRings:6,gridSpokes:12,cardClearancePx:132,notesNamespace:'afn_sky_'}, window.__WOLF_SKY_CONFIG || {});
