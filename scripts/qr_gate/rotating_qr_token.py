import base64, hashlib, hmac, json, os, secrets, sys, time

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

def b64url_decode(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)

def mint_token(secret: bytes, scope: str = "driver-portal", ttl_sec: int = 120) -> str:
    now = int(time.time())
    payload = {
        "v": 1,
        "scope": scope,
        "iat": now,
        "exp": now + ttl_sec,
        "jti": secrets.token_urlsafe(12),
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    sig = hmac.new(secret, raw, hashlib.sha256).digest()
    return f"{b64url(raw)}.{b64url(sig)}"

def verify_token(secret: bytes, token: str, seen_jtis: set[str], expected_scope: str = "driver-portal") -> tuple[bool, str]:
    try:
        raw_b64, sig_b64 = token.split(".", 1)
        raw = b64url_decode(raw_b64)
        sig = b64url_decode(sig_b64)
    except Exception:
        return False, "malformed_token"
    expected = hmac.new(secret, raw, hashlib.sha256).digest()
    if not hmac.compare_digest(sig, expected):
        return False, "bad_signature"
    payload = json.loads(raw.decode("utf-8"))
    if payload.get("scope") != expected_scope:
        return False, "bad_scope"
    now = int(time.time())
    if now > int(payload.get("exp", 0)):
        return False, "expired"
    jti = str(payload.get("jti", ""))
    if not jti or jti in seen_jtis:
        return False, "replayed_or_missing_jti"
    seen_jtis.add(jti)
    return True, f"ok:{jti}"

if __name__ == "__main__":
    secret_hex = os.environ.get("WOLF_QR_HMAC_HEX", "")
    if not secret_hex:
        print("Set WOLF_QR_HMAC_HEX (e.g. openssl rand -hex 32)", file=sys.stderr)
        sys.exit(2)
    secret = bytes.fromhex(secret_hex)
    seen = set()
    tok = mint_token(secret, ttl_sec=120)
    print("TOKEN:", tok)
    print("FIRST_VERIFY:", verify_token(secret, tok, seen))
    print("REPLAY_VERIFY:", verify_token(secret, tok, seen))
