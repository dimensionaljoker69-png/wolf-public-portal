(() => {
  const suiteMount = document.getElementById("wolf-greek-suite-grid");
  const receiptsMount = document.getElementById("wolf-approval-receipts");
  const form = document.getElementById("wolf-scope-form");
  if (!suiteMount || !form) return;

  const STORAGE_KEY = "wolf_customer_approvals_v1";

  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  function loadApprovals() {
    try {
      const parsed = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveApprovals(list) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(list.slice(0, 50)));
    } catch {}
  }

  async function sha256Hex(text) {
    if (window.crypto && window.crypto.subtle) {
      const buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
      return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("");
    }
    return "local-" + Date.now().toString(16);
  }

  async function renderSuite() {
    try {
      const res = await fetch("assets/customer_suite_manifest.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const publicServices = (data.services || []).filter((s) => s.tier !== "ADMIN_ONLY");
      suiteMount.innerHTML = publicServices
        .map((svc) => {
          const isExt = svc.route.startsWith("http");
          const attrs = isExt ? `target="_blank" rel="noopener noreferrer"` : "";
          return `
            <article style="padding:14px;border:1px solid #1e293b;border-radius:10px;background:#0b1220;display:flex;flex-direction:column;justify-content:space-between;gap:8px;">
              <div>
                <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:4px;">
                  <strong style="color:#38bdf8;font-size:1.05rem;">${esc(svc.name)}</strong>
                  <span style="padding:2px 8px;border-radius:999px;background:#0f172a;border:1px solid #334155;color:#93c5fd;font-size:0.75rem;">${esc(svc.legacy)}</span>
                </div>
                <p style="color:#cbd5e1;font-size:0.9rem;line-height:1.4;margin:0;">${esc(svc.role)}</p>
              </div>
              <a href="${esc(svc.route)}" ${attrs} style="display:inline-block;margin-top:6px;padding:7px 12px;border-radius:7px;border:1px solid #38bdf8;background:#0c4a6e;color:#f8fafc;text-decoration:none;font-weight:700;font-size:0.85rem;text-align:center;">Open ${esc(svc.name)} Portal</a>
            </article>`;
        })
        .join("");
    } catch (err) {
      suiteMount.innerHTML = `<div style="padding:12px;border:1px solid #7f1d1d;border-radius:8px;color:#fca5a5;">Unable to load customer suite manifest: ${esc(err.message)}</div>`;
    }
  }

  function renderReceipts() {
    const items = loadApprovals();
    if (!items.length) {
      receiptsMount.innerHTML = `<p style="color:#94a3b8;font-size:0.9rem;">No customer-approved work scopes logged on this device yet. Use the form above during a live call or Meet session to lock in an approved work order.</p>`;
      return;
    }
    receiptsMount.innerHTML = items
      .map(
        (r, idx) => `
        <article style="padding:12px;border:1px solid #065f46;border-radius:9px;background:#071318;display:flex;flex-direction:column;gap:5px;">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;">
            <strong style="color:#6ee7b7;">APPROVED #${items.length - idx} &bull; ${esc(r.vertical)} (${esc(r.corridor)})</strong>
            <span style="font-size:0.78rem;color:#94a3b8;">${esc(r.timestamp_utc)}</span>
          </div>
          <div style="color:#f8fafc;font-size:0.92rem;">Client / Partner: <strong>${esc(r.client)}</strong> | Participants: ${esc(r.participants)} | Agreed Rate/Quote: <strong>${esc(r.quote)}</strong></div>
          <div style="color:#cbd5e1;font-size:0.88rem;">Scope: ${esc(r.scope)}</div>
          <div style="font-family:monospace;font-size:0.75rem;color:#38bdf8;">Approval Digest: ${esc(r.digest.slice(0, 24))}...</div>
        </article>`
      )
      .join("");
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(form);
    const client = String(fd.get("client") || "").trim();
    const participants = String(fd.get("participants") || "Direct 1-on-1").trim();
    const vertical = String(fd.get("vertical") || "Logistics & Supply").trim();
    const corridor = String(fd.get("corridor") || "NATIONWIDE").trim();
    const quote = String(fd.get("quote") || "Direct agreed terms").trim();
    const scope = String(fd.get("scope") || "").trim();
    if (!client || !scope) return;

    const timestamp_utc = new Date().toISOString();
    const raw = JSON.stringify({ client, participants, vertical, corridor, quote, scope, timestamp_utc });
    const digest = await sha256Hex(raw);

    const list = loadApprovals();
    list.unshift({ client, participants, vertical, corridor, quote, scope, timestamp_utc, digest });
    saveApprovals(list);
    form.reset();
    renderReceipts();
  });

  const copyBtn = document.getElementById("wolf-copy-ledger");
  if (copyBtn) {
    copyBtn.addEventListener("click", async () => {
      const payload = JSON.stringify(loadApprovals(), null, 2);
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(payload);
        copyBtn.textContent = "Copied JSON Ledger!";
      }
    });
  }

  renderSuite();
  renderReceipts();
})();
