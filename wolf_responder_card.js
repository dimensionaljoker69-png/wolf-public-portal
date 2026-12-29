(() => {
  const MODAL_ID = "wolf-responder-modal";

  function openResponderCard(payload = {}) {
    let el = document.getElementById(MODAL_ID);
    if (!el) {
      el = document.createElement("div");
      el.id = MODAL_ID;
      el.setAttribute("role", "dialog");
      el.setAttribute("aria-modal", "true");
      el.setAttribute("aria-label", "Show to First Responder");
      el.className = "wolf-responder-view";
      el.style.cssText =
        "position:fixed;inset:16px;z-index:100000;overflow:auto;box-shadow:0 0 0 9999px rgba(0,0,0,0.75);";
      document.body.appendChild(el);
    }

    const name = payload.name || "Local Emergency Card";
    const notes = payload.notes || "Offline Ark local-only card. Call 911 for immediate dispatch.";
    const allergies = payload.allergies || "None listed";
    const contact = payload.contact || "None listed";

    el.innerHTML = `
      <div style="display:flex;justify-content:space-between;gap:12px;align-items:center;margin-bottom:14px;">
        <strong style="font-size:1.5rem;">FIRST RESPONDER VIEW</strong>
        <div style="display:flex;gap:8px;">
          <button type="button" onclick="window.print()" style="padding:10px 14px;font-weight:800;">Print</button>
          <button type="button" id="wolf-responder-close" style="padding:10px 14px;font-weight:800;">Close</button>
        </div>
      </div>
      <p><strong>Name:</strong> ${escapeHtml(name)}</p>
      <p><strong>Critical Notes:</strong> ${escapeHtml(notes)}</p>
      <p><strong>Allergies / Meds:</strong> ${escapeHtml(allergies)}</p>
      <p><strong>Emergency Contact:</strong> ${escapeHtml(contact)}</p>
    `;

    el.querySelector("#wolf-responder-close").onclick = () => el.remove();
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  window.WolfResponderCard = { open: openResponderCard };
})();
