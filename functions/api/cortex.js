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

  const target = env.CORTEX_URL || "https://script.google.com/macros/s/AKfycbzIiMBnzJbD0S6zpOvLe55BzzBGY7Kt4i_ITtxi1ak33Qf9oBbKN_aqaw-bKJAXHzPzpg/exec";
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
