export async function onRequest(context) {
  const { request, env } = context;
  const cors = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type"
  };

  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: cors });
  }

  // WOLF_ADMIN_GATE: require admin token when configured for mutations/uplink
  const gateSecret = (env.WOLF_GATE_SECRET || "").trim();
  const provided =
    (request.headers.get("authorization") || "").replace(/^Bearer\s+/i, "").trim() ||
    (request.headers.get("x-wolf-admin-key") || "").trim();
  if (request.method !== "OPTIONS" && gateSecret && provided !== gateSecret) {
    return new Response(JSON.stringify({ ok: false, error: "ADMIN_AUTH_REQUIRED" }), {
      status: 401,
      headers: Object.assign({ "Content-Type": "application/json;charset=utf-8" }, cors),
    });
  }
  const target = (env.CORTEX_URL || "").trim();
  if (!target) {
    return new Response(JSON.stringify({ ok: false, error: "CORTEX_URL_NOT_CONFIGURED" }), {
      status: 503,
      headers: Object.assign({ "Content-Type": "application/json;charset=utf-8" }, cors),
    });
  }
  const init = {
    method: request.method,
    headers: { "Content-Type": "text/plain;charset=utf-8" },
    redirect: "follow"
  };

  if (request.method !== "GET" && request.method !== "HEAD") {
    init.body = await request.text();
  }

  try {
    const upstream = await fetch(target, init);
    const body = await upstream.text();
    return new Response(body, {
      status: upstream.status,
      headers: Object.assign({ "Content-Type": "application/json;charset=utf-8" }, cors)
    });
  } catch (err) {
    return new Response(JSON.stringify({ ok: false, error: String(err) }), {
      status: 502,
      headers: Object.assign({ "Content-Type": "application/json;charset=utf-8" }, cors)
    });
  }
}
