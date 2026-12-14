(function () {
  if (!navigator.geolocation) return;
  const nativeGet = navigator.geolocation.getCurrentPosition.bind(navigator.geolocation);
  window.wolfAllowAutoGeo = false;
  navigator.geolocation.getCurrentPosition = function (ok, err, opts) {
    if (!window.wolfAllowAutoGeo) {
      if (typeof err === "function") err({ code: 1, message: "Opt-in only" });
      return;
    }
    return nativeGet(ok, err, opts);
  };
  window.wolfTriggerOptInLocation = function (cb) {
    window.wolfAllowAutoGeo = true;
    nativeGet(
      p => { window.wolfAllowAutoGeo = false; if (cb) cb(null, p); },
      e => { window.wolfAllowAutoGeo = false; if (cb) cb(e, null); },
      { enableHighAccuracy: false, timeout: 8000 }
    );
  };
})();
