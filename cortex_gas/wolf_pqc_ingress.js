// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
function verifyWolfBridgeIngress_(rawBody, signatureHex, timestampSec, sharedSecret) {
  const nowSec = Math.floor(Date.now() / 1000);
  const skewSec = Math.abs(nowSec - Number(timestampSec));
  if (!Number.isFinite(skewSec) || skewSec > 60) {
    throw new Error("WOLF_PQC_INGRESS_REPLAY_WINDOW_EXCEEDED");
  }

  const canonical = String(timestampSec) + "." + String(rawBody);
  const macBytes = Utilities.computeHmacSha256Signature(canonical, sharedSecret);
  const expectedHex = macBytes
    .map(function (b) {
      const v = b < 0 ? b + 256 : b;
      return ("0" + v.toString(16)).slice(-2);
    })
    .join("");

  if (expectedHex.length !== String(signatureHex).length) {
    throw new Error("WOLF_PQC_INGRESS_MAC_LENGTH_MISMATCH");
  }

  let diff = 0;
  const provided = String(signatureHex).toLowerCase();
  for (let i = 0; i < expectedHex.length; i++) {
    diff |= expectedHex.charCodeAt(i) ^ provided.charCodeAt(i);
  }
  if (diff !== 0) {
    throw new Error("WOLF_PQC_INGRESS_INVALID_SIGNATURE");
  }
  return true;
}
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
