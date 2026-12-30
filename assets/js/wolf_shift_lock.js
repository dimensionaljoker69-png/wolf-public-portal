(() => {
  const ENDPOINT = "/api/cortex";
  const STORAGE_KEY = "wolf_shift_locks";
  const DISPATCH_PHONE = "678-748-0033";

  const initShiftLock = () => {
    const form = document.getElementById("wolf-shift-lock-form");
    const out = document.getElementById("wolf-shift-lock-out");
    if (!form || !out) return;

    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();

      const fd = new FormData(form);
      const code = "WOLF-SHIFT-" + Math.random().toString(36).slice(2, 6).toUpperCase();
      const rec = {
        type: "shift_lock",
        code: code,
        party: String(fd.get("party") || ""),
        industry: String(fd.get("industry") || ""),
        area: String(fd.get("area") || ""),
        window: String(fd.get("window") || ""),
        contact: String(fd.get("contact") || ""),
        notes: String(fd.get("notes") || ""),
        ts: new Date().toISOString()
      };

      try {
        const list = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
        list.unshift(rec);
        localStorage.setItem(STORAGE_KEY, JSON.stringify(list.slice(0, 25)));
      } catch (_) {}

      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 5000);
      let synced = false;

      try {
        const res = await fetch(ENDPOINT, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(rec),
          signal: controller.signal
        });
        synced = res.ok;
      } catch (_) {
        synced = false;
      } finally {
        clearTimeout(timer);
      }

      const summary = rec.party + " | " + rec.industry + " | " + rec.area + " | " + rec.window;
      out.textContent = synced
        ? "LIVE SYNCED " + code + " (" + summary + "). Logged to dispatch queue. Call/text " + DISPATCH_PHONE + " with this code for urgent dispatch."
        : "SAVED LOCALLY " + code + " (" + summary + "). Call/text " + DISPATCH_PHONE + " with this code to confirm dispatch.";

      form.reset();
    });
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initShiftLock, { once: true });
  } else {
    initShiftLock();
  }
})();
