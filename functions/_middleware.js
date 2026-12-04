export async function onRequest(context) {
  const response = await context.next();
  const newResponse = new Response(response.body, response);

  if (newResponse.headers.get("Content-Type")?.includes("text/html")) {
    newResponse.headers.set(
      "Content-Security-Policy",
      [
        "default-src 'self'",
        "script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://cdnjs.cloudflare.com https://unpkg.com https://cdn.jsdelivr.net https://www.youtube.com https://s.ytimg.com",
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://unpkg.com",
        "font-src 'self' data: https://fonts.gstatic.com",
        "img-src 'self' data: blob: https:",
        "media-src 'self' data: blob: https:",
        "connect-src 'self' data: blob: https://script.google.com https://script.googleusercontent.com https:",
        "frame-src 'self' https://www.youtube.com https://www.youtube-nocookie.com",
        "frame-ancestors 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "upgrade-insecure-requests"
      ].join("; ") + ";"
    );
  }
  return newResponse;
}
