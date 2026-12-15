(() => {
  "use strict";

  const STORAGE_PREFIX = "WOLF_SESSION_";

  function generateSessionCode(prefix = "WOLF-RM") {
    const rand = Math.floor(1000 + Math.random() * 9000);
    return `${prefix}-${rand}`;
  }

  function buildPublicRoomQuote(spec) {
    const code = spec.sessionCode || generateSessionCode("WOLF-RM");
    const sqft = Math.max(1, Number(spec.roomSqFt) || 150);
    const finishMultiplier = spec.finishTier === "commercial" ? 1.35 : spec.finishTier === "pro" ? 1.18 : 1.0;
    const baseRetail = Math.round(sqft * 2.45 * finishMultiplier * 100) / 100;
    const freightEstimate = Math.round(Math.max(65, sqft * 0.35) * 100) / 100;
    const quote = {
      sessionCode: code,
      updatedAtUtc: Math.floor(Date.now() / 1000),
      division: spec.division || "steel-daddies-and-more",
      roomLabel: String(spec.roomLabel || "Custom Room").slice(0, 64),
      roomSqFt: sqft,
      colors: {
        wall: spec.wallColor || "#2f4f3e",
        trim: spec.trimColor || "#1c2229",
        accent: spec.accentColor || "#d4af37"
      },
      publicRetailSubtotal: baseRetail,
      publicFreightEstimate: freightEstimate,
      publicEstimatedTotal: Math.round((baseRetail + freightEstimate) * 100) / 100
    };
    try {
      localStorage.setItem(`${STORAGE_PREFIX}${code}`, JSON.stringify(quote));
    } catch (_err) {
      // Ignore storage quota errors in restricted webviews
    }
    return quote;
  }

  function loadMirroredSession(sessionCode) {
    const clean = String(sessionCode || "").trim().toUpperCase();
    if (!clean) return null;
    try {
      const raw = localStorage.getItem(`${STORAGE_PREFIX}${clean}`);
      return raw ? JSON.parse(raw) : null;
    } catch (_err) {
      return null;
    }
  }

  function hasValidQrGateParams(searchStr = window.location.search) {
    const params = new URLSearchParams(searchStr || "");
    const token = (params.get("qr_gate") || "").trim();
    return token.length >= 16;
  }

  function enforceQrGateLock(containerEl, role = "driver") {
    if (!containerEl) return false;
    if (hasValidQrGateParams()) {
      containerEl.dataset.qrUnlocked = "true";
      containerEl.dataset.qrRole = role;
      return true;
    }
    containerEl.dataset.qrUnlocked = "false";
    containerEl.innerHTML = `<div style="padding:16px;border:1px solid #f5c518;background:#11161c;color:#f5c518;font-family:monospace;"><strong>QR ACCESS REQUIRED (${role.toUpperCase()})</strong><p style="color:#d4d4d8;margin-top:8px;">Scan a valid signed Steel Daddies / W.O.L.F. QR pass to open this ${role} manifest.</p></div>`;
    return false;
  }

  function buildNationwideTicketMeta(input = {}) {
    const ticketId = input.ticketId || generateSessionCode("SD-US");
    const corridor = String(input.corridor || "US-NATIONWIDE").trim().toUpperCase();
    const stopCount = Math.max(1, Number(input.stopCount) || 1);
    const linkedSession = String(input.linkedSession || "").trim().toUpperCase();
    return {
      ticketId,
      corridor,
      stopCount,
      linkedSession,
      scopeTier: stopCount > 3 || corridor.includes("US-") ? "NATIONWIDE_MULTI_STOP" : "REGIONAL_DISPATCH",
      createdAtUtc: Math.floor(Date.now() / 1000)
    };
  }

  function formatNationwideTicketSummary(ticket = {}, meta = {}) {
    const parts = [
      `[${meta.ticketId || "SD-US"}]`,
      `Corridor: ${meta.corridor || "US-NATIONWIDE"}`,
      `Stops: ${meta.stopCount || 1}`,
      ticket.contact ? `Contact: ${ticket.contact}` : "",
      ticket.area ? `Area: ${ticket.area}` : "",
      ticket.jobType ? `Job: ${ticket.jobType}` : "",
      meta.linkedSession ? `RoomRef: ${meta.linkedSession}` : "",
      ticket.notes ? `Notes: ${ticket.notes}` : ""
    ].filter(Boolean);
    return parts.join(" | ");
  }

  window.WolfPortalBridge = {
    generateSessionCode,
    buildPublicRoomQuote,
    loadMirroredSession,
    hasValidQrGateParams,
    enforceQrGateLock,
    buildNationwideTicketMeta,
    formatNationwideTicketSummary
  };
})();
