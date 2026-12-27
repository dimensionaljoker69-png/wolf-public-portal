(function () {
  const CORTEX_URL = "https://script.google.com/macros/s/AKfycbzIiMBnzJbD0S6zpOvLe55BzzBGY7Kt4i_ITtxi1ak33Qf9oBbKN_aqaw-bKJAXHzPzpg/exec";
  const QKEY = "WOLF_PORTAL_CORTEX_QUEUE";

  async function postPacket(tab, records) {
    const res = await fetch(CORTEX_URL, {
      method: "POST",
      headers: { "Content-Type": "text/plain;charset=utf-8" },
      body: JSON.stringify({
        app_id: "STEEL_DADDIES_COMMERCIAL",
        hemisphere: "RIGHT",
        mode: "INTERACTIVE",
        tab: tab,
        records: records
      })
    });
    if (!res.ok) throw new Error("HTTP " + res.status);
    return await res.json();
  }

  async function flushQueue() {
    const q = JSON.parse(localStorage.getItem(QKEY) || "[]");
    if (!q.length || !navigator.onLine) return;
    const remaining = [];
    for (const item of q) {
      try {
        const out = await postPacket(item.tab, [item.record]);
        if (!out || !out.ok) remaining.push(item);
      } catch (_) {
        remaining.push(item);
      }
    }
    localStorage.setItem(QKEY, JSON.stringify(remaining));
  }

  function enqueueAndFlush(tab, record) {
    const q = JSON.parse(localStorage.getItem(QKEY) || "[]");
    q.push({
      tab: tab,
      record: Object.assign({
        ts_epoch_ms: Date.now(),
        source_page: window.location.pathname.split("/").pop() || "portal"
      }, record)
    });
    localStorage.setItem(QKEY, JSON.stringify(q));
    flushQueue();
  }

  window.addEventListener("online", flushQueue);
  flushQueue();

  // 1. Wrap sendSmsTicket() on tree / shoring / cleaning / employment
  if (typeof window.sendSmsTicket === "function") {
    const origSendSms = window.sendSmsTicket;
    window.sendSmsTicket = function () {
      const name = (document.getElementById("d_name")?.value || "").trim();
      const area = (document.getElementById("d_area")?.value || "").trim();
      const job = (document.getElementById("d_job")?.value || "").trim();
      const notes = (document.getElementById("d_notes")?.value || "").trim();
      if (name || area || notes) {
        enqueueAndFlush("COMMERCIAL_TICKETS", {
          contact_name: name,
          service_area: area,
          job_type: job,
          notes: notes,
          channel: "SMS_TICKET"
        });
      }
      return origSendSms.apply(this, arguments);
    };
  }

  // 2. Hook employment.html job board form
  const jobForm = document.getElementById("wolf-job-board-form");
  if (jobForm) {
    jobForm.addEventListener("submit", () => {
      const fd = new FormData(jobForm);
      enqueueAndFlush("EMPLOYMENT_BOARD", {
        party: String(fd.get("party") || "").trim(),
        industry: String(fd.get("industry") || "").trim(),
        area: String(fd.get("area") || "").trim(),
        shift: String(fd.get("shift") || "").trim(),
        contact: String(fd.get("contact") || "").trim(),
        notes: String(fd.get("notes") || "").trim()
      });
    });
  }

  // 3. Hook marketplace.html dispatch form
  const dispForm = document.getElementById("dispatch-form");
  if (dispForm) {
    dispForm.addEventListener("submit", () => {
      enqueueAndFlush("MARKETPLACE_DISPATCH", {
        bay: (document.getElementById("d-bay")?.value || "").trim(),
        priority: (document.getElementById("d-priority")?.value || "").trim(),
        location: (document.getElementById("d-location")?.value || "").trim(),
        contact: (document.getElementById("d-contact")?.value || "").trim(),
        scope: (document.getElementById("d-scope")?.value || "").trim()
      });
    });
  }
})();
