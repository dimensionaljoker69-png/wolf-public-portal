export async function safeFetch(url, options = {}, timeoutMs = 8000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...options, signal: controller.signal });
    if (!res.ok) {
      return {
        ok: false,
        status: res.status,
        degraded: res.status === 402 || res.status === 429 || res.status >= 500,
        data: null,
        error: `HTTP_${res.status}`,
      };
    }
    const contentType = res.headers.get("content-type") || "";
    const data = contentType.includes("application/json") ? await res.json() : await res.text();
    return { ok: true, status: res.status, degraded: false, data, error: null };
  } catch (err) {
    return {
      ok: false,
      status: 0,
      degraded: true,
      data: null,
      error: err?.name === "AbortError" ? "TIMEOUT" : "NETWORK_ERROR",
    };
  } finally {
    clearTimeout(timer);
  }
}

export function renderStatusBanner(containerId, result) {
  const el = document.getElementById(containerId);
  if (!el) return;
  if (result.ok) {
    el.textContent = "";
    el.hidden = true;
    return;
  }
  el.hidden = false;
  el.setAttribute("role", "alert");
  el.textContent = `DEGRADED MODE (${result.error}): showing local/cached state.`;
}
