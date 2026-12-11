#!/data/data/com.termux/files/usr/bin/bash
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
set -uo pipefail

WOLF_DIR="$HOME/git_prod/Zeus"
CBOM_OUT="$WOLF_DIR/telemetry/wolf_cbom_$(date -u +%Y%m%dT%H%M%SZ).json"
mkdir -p "$WOLF_DIR/telemetry" "$HOME/.ssh" "$PREFIX/etc/ssh" "$HOME/.config/sops/age"

echo "[F1] Auditing versions & generating W.O.L.F. CBOM..."
export SSH_VER="$(ssh -V 2>&1 || true)"
export OSSL_VER="$(openssl version 2>&1 || true)"
export CFD_VER="$(cloudflared --version 2>&1 | head -n 1 || echo 'not-installed')"
export AGE_VER="$(age --version 2>&1 | head -n 1 || echo 'not-installed')"
export SOPS_VER="$(sops --version 2>&1 | head -n 1 || echo 'not-installed')"
export EDGE_WOLF_KEX="$(openssl s_client -connect warriorsoflightwolf.org:443 -groups X25519MLKEM768 </dev/null 2>&1 | grep -m1 'Negotiated TLS1.3 group:' || echo 'handshake-check-failed')"
export EDGE_BEAST_KEX="$(openssl s_client -connect warriorsoflightbeastmode.com:443 -groups X25519MLKEM768 </dev/null 2>&1 | grep -m1 'Negotiated TLS1.3 group:' || echo 'handshake-check-failed')"
export CBOM_OUT

python3 - <<'PY'
import json, os, platform
from datetime import datetime, timezone

cbom = {
    "schema": "wolf-cbom-v1",
    "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "node": platform.node(),
    "arch": platform.machine(),
    "tooling": {
        "openssh": os.environ.get("SSH_VER", "").strip(),
        "openssl": os.environ.get("OSSL_VER", "").strip(),
        "cloudflared": os.environ.get("CFD_VER", "").strip(),
        "age": os.environ.get("AGE_VER", "").strip(),
        "sops": os.environ.get("SOPS_VER", "").strip(),
    },
    "edge_tls_probe": {
        "warriorsoflightwolf.org": os.environ.get("EDGE_WOLF_KEX", "").strip(),
        "warriorsoflightbeastmode.com": os.environ.get("EDGE_BEAST_KEX", "").strip(),
    },
    "mesh_nodes": [
        {"name": "moto-pad-citadel", "model": "XT2575-4", "role": "primary-citadel"},
        {"name": "moto-g-stylus", "ip": "192.168.1.92", "role": "logistics"},
        {"name": "moto-g-power", "ip": "192.168.1.94", "role": "peer-node"},
        {"name": "moto-g-2025", "role": "anti-node"},
    ],
}

with open(os.environ["CBOM_OUT"], "w", encoding="utf-8") as f:
    json.dump(cbom, f, indent=2)
PY

echo "[F2] Hardening OpenSSH mesh to mlkem768x25519-sha256..."
touch "$HOME/.ssh/config"
chmod 600 "$HOME/.ssh/config"
if ! grep -q "WOLF-PQC-KEX" "$HOME/.ssh/config"; then
  cat >> "$HOME/.ssh/config" <<'SSHCONF'

# WOLF-PQC-KEX
Host 192.168.1.92 192.168.1.94 *.warriorsoflightwolf.org
    KexAlgorithms mlkem768x25519-sha256
    HostKeyAlgorithms ssh-ed25519
    PubkeyAcceptedAlgorithms ssh-ed25519
SSHCONF
fi

if [ -f "$PREFIX/etc/ssh/sshd_config" ] && ! grep -q "WOLF-PQC-KEX" "$PREFIX/etc/ssh/sshd_config"; then
  cat >> "$PREFIX/etc/ssh/sshd_config" <<'SSHDCONF'

# WOLF-PQC-KEX
KexAlgorithms mlkem768x25519-sha256
HostKeyAlgorithms ssh-ed25519
PubkeyAcceptedAlgorithms ssh-ed25519
SSHDCONF
fi

echo "[F3] Checking OpenSSH 10.6+ for hybrid ssh-mldsa44-ed25519 readiness..."
if ssh -Q key 2>/dev/null | grep -q "ssh-mldsa44-ed25519"; then
  if [ ! -f "$HOME/.ssh/id_mldsa44_ed25519" ]; then
    ssh-keygen -t mldsa44-ed25519 -N "" -f "$HOME/.ssh/id_mldsa44_ed25519" -C "dimensional@wolf-citadel"
  fi
  echo "Hybrid ML-DSA key ready: $HOME/.ssh/id_mldsa44_ed25519.pub"
else
  echo "OpenSSH < 10.6 detected ($SSH_VER): keeping ed25519 auth + mlkem768x25519-sha256 KEX."
fi

echo "[F4] Checking age ML-KEM-768 hybrid recipient support..."
if command -v age-keygen >/dev/null 2>&1 && age-keygen --help 2>&1 | grep -q "\-pq"; then
  PQ_KEY_FILE="$HOME/.config/sops/age/wolf_pq_keys.txt"
  if [ ! -f "$PQ_KEY_FILE" ]; then
    age-keygen -pq -o "$PQ_KEY_FILE"
    chmod 600 "$PQ_KEY_FILE"
  fi
  echo "PQ age public recipient: $(grep -o 'age1pq1[a-z0-9]*' "$PQ_KEY_FILE" || true)"
else
  echo "age < 1.3.0 or not installed ($AGE_VER): run pkg upgrade age when ready."
fi

echo "[F5] Verifying CBOM JSON & local SSH KEX configuration..."
cat "$CBOM_OUT"
ssh -G 192.168.1.92 | grep -E "^(kexalgorithms|hostkeyalgorithms) " || true
echo "CBOM verified at: $CBOM_OUT"
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
