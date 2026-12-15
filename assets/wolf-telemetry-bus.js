// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
(() => {
  "use strict";
  const INGRESS_URL = "https://script.google.com/macros/s/AKfycbzq22Uhx3ZfbYHN_tZHP6of1dy5oLG5Av_ZwB8J8qgNZt3ZNuwq4bbam74ZTGi2Mq3-gw/exec";
  const QUEUE_KEY = "wolf_feedback_queue_v1";
  const bus = typeof BroadcastChannel !== "undefined" ? new BroadcastChannel("wolf_os_bus") : null;
  let deadClicks = 0, lastClickTs = 0;

  function makeCloudEvent(type, data, subject) {
    return {
      specversion: "1.0",
      id: `wolf-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 7)}`,
      source: window.location.pathname || "/apps/open_world/",
      type,
      subject: subject || document.title || "W.O.L.F. OS",
      time: new Date().toISOString(),
      data
    };
  }

  async function transmit(evt) {
    if (bus) { try { bus.postMessage(evt); } catch {} }
    try {
      const res = await fetch(INGRESS_URL, {
        method: "POST",
        headers: { "Content-Type": "text/plain;charset=utf-8" },
        body: JSON.stringify({
          page: evt.source,
          type: evt.type,
          handle: evt.data?.tester || "TelemetryBus",
          note: `[CloudEvent ${evt.type}] ${JSON.stringify(evt.data).slice(0, 420)}`
        })
      });
      if (res && res.ok) return true;
    } catch {}
    try {
      const q = JSON.parse(localStorage.getItem(QUEUE_KEY) || "[]");
      q.push({ page: evt.source, type: evt.type, note: JSON.stringify(evt), ts: evt.time });
      localStorage.setItem(QUEUE_KEY, JSON.stringify(q.slice(-40)));
    } catch {}
    return false;
  }

  function emit(type, data, subject) {
    return transmit(makeCloudEvent(type, data || {}, subject));
  }

  window.addEventListener("error", (e) => {
    emit("wolf.telemetry.runtime_error", { msg: e.message, file: e.filename?.split("/").pop(), line: e.lineno });
  });
  window.addEventListener("unhandledrejection", (e) => {
    emit("wolf.telemetry.promise_rejection", { reason: String(e.reason).slice(0, 200) });
  });
  document.addEventListener("click", (e) => {
    const interactive = e.target && e.target.closest("button,a,input,select,textarea,[role='button']");
    if (interactive) { deadClicks = 0; return; }
    const now = Date.now();
    deadClicks = now - lastClickTs < 1800 ? deadClicks + 1 : 1;
    lastClickTs = now;
    if (deadClicks === 4) {
      emit("wolf.telemetry.friction_deadclicks", { tag: e.target?.tagName, x: Math.round(e.clientX), y: Math.round(e.clientY) });
    }
  });

  window.WolfTelemetry = { emit, makeCloudEvent };
})();
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
