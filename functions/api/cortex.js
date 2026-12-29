export async function onRequest(context) {
  const { request, env } = context;
  const cors = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, x-wolf-admin-key"
  };

  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: cors });
  }

  const gateSecret = (env.WOLF_GATE_SECRET || "").trim();
  const authHeader = (request.headers.get("authorization") || "").replace(/^Bearer\s+/i, "").trim();
  const adminKey = (request.headers.get("x-wolf-admin-key") || "").trim();
  const provided = authHeader || adminKey;

  if (gateSecret && provided !== gateSecret) {
    return new Response(JSON.stringify({ ok: false, error: "ADMIN_AUTH_REQUIRED" }), {
      status: 401,
      headers: Object.assign({ "Content-Type": "application/json;charset=utf-8" }, cors)
    });
  }

  const target = (env.CORTEX_URL || "").trim();
  if (!target) {
    return new Response(JSON.stringify({ ok: false, error: "CORTEX_URL_NOT_CONFIGURED" }), {
      status: 501,
      headers: Object.assign({ "Content-Type": "application/json;charset=utf-8" }, cors)
    });
  }

  const headers = new Headers();
  const incomingType = request.headers.get("content-type");
  headers.set("Content-Type", incomingType || "application/json;charset=utf-8");
  if (authHeader) headers.set("Authorization", `Bearer ${authHeader}`);
  if (adminKey) headers.set("x-wolf-admin-key", adminKey);

  const init = { method: request.method, headers, redirect: "follow" };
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
