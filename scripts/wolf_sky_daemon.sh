#!/usr/bin/env bash
set -euo pipefail

ROOT="$HOME/wolf_public_portals/site_main"
REFRESH="$ROOT/scripts/refresh_sky_sentinel.sh"
PID_FILE="$HOME/.wolf_sky_daemon.pid"
LOG_FILE="$HOME/wolf_sky_daemon.log"
HEARTBEAT="$ROOT/apps/sky_sentinel/captures/daemon_heartbeat.json"
DEFAULT_INTERVAL=900

write_heartbeat() {
  local status="$1"
  local interval="$2"
  local pid_val="$3"
  python3 - "$HEARTBEAT" "$status" "$interval" "$pid_val" <<'PY'
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
p = Path(sys.argv[1])
now = datetime.now(timezone.utc)
interval = int(sys.argv[3])
doc = {
    "status": sys.argv[2],
    "pid": int(sys.argv[4]),
    "interval_sec": interval,
    "last_run_utc": now.isoformat(),
    "next_run_utc": (now + timedelta(seconds=interval)).isoformat() if interval > 0 else None,
}
tmp = p.with_name(f".{p.name}.tmp")
tmp.write_text(json.dumps(doc, indent=2), encoding="utf-8")
tmp.replace(p)
PY
}

is_running() {
  [ -f "$PID_FILE" ] || return 1
  local pid
  pid="$(cat "$PID_FILE" 2>/dev/null || true)"
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null
}

case "${1:-status}" in
  start)
    INTERVAL="${2:-$DEFAULT_INTERVAL}"
    if is_running; then
      echo "WOLF Sky Daemon already running (PID $(cat "$PID_FILE"))"
      exit 0
    fi
    nohup bash -c '
      ROOT="$1"; REFRESH="$2"; HEARTBEAT="$3"; INTERVAL="$4"
      while true; do
        if "$REFRESH" >> "$HOME/wolf_sky_daemon.log" 2>&1; then
          STATUS="OK"
        else
          STATUS="WARN_RETRY"
        fi
        python3 - "$HEARTBEAT" "$STATUS" "$INTERVAL" "$$" <<'\''PY'\''
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
p = Path(sys.argv[1])
now = datetime.now(timezone.utc)
interval = int(sys.argv[3])
doc = {
    "status": sys.argv[2],
    "pid": int(sys.argv[4]),
    "interval_sec": interval,
    "last_run_utc": now.isoformat(),
    "next_run_utc": (now + timedelta(seconds=interval)).isoformat(),
}
tmp = p.with_name(f".{p.name}.tmp")
tmp.write_text(json.dumps(doc, indent=2), encoding="utf-8")
tmp.replace(p)
PY
        sleep "$INTERVAL"
      done
    ' _ "$ROOT" "$REFRESH" "$HEARTBEAT" "$INTERVAL" >/dev/null 2>&1 &
    echo $! > "$PID_FILE"
    echo "WOLF Sky Daemon started (PID $!, interval=${INTERVAL}s, log=$LOG_FILE)"
    ;;
  stop)
    if is_running; then
      kill "$(cat "$PID_FILE")" 2>/dev/null || true
      rm -f "$PID_FILE"
      write_heartbeat "STOPPED" 0 0
      echo "WOLF Sky Daemon stopped."
    else
      rm -f "$PID_FILE"
      echo "WOLF Sky Daemon is not running."
    fi
    ;;
  once)
    "$REFRESH"
    write_heartbeat "MANUAL_OK" 0 "$$"
    echo "WOLF Sky Daemon single refresh complete."
    ;;
  status)
    if is_running; then
      echo "RUNNING (PID $(cat "$PID_FILE"))"
    else
      echo "STOPPED"
    fi
    [ -f "$HEARTBEAT" ] && cat "$HEARTBEAT" || echo "No heartbeat yet."
    ;;
  *)
    echo "Usage: $0 {start [interval_sec]|stop|status|once}"
    exit 1
    ;;
esac
