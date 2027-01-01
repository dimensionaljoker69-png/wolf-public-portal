#!/usr/bin/env bash
set -u

REPO="/data/data/com.termux/files/home/git_prod/Zeus"
TELEM="$REPO/.wolf_telemetry"
BRIEF="$TELEM/morning_brief.txt"
BACKUP="$TELEM/morning_brief.last.txt"
BOOT="$TELEM/boot_context.txt"

mkdir -p "$TELEM"
[ -x "$REPO/scripts/wolf_state_sync.sh" ] && "$REPO/scripts/wolf_state_sync.sh" boot 2>/dev/null || true
[ -f "$BRIEF" ] && cp -f "$BRIEF" "$BACKUP" 2>/dev/null || true

if [ -s "$BOOT" ]; then
  cat "$BOOT"
  echo "---"
fi

if [ -s "$BRIEF" ]; then
  head -n 22 "$BRIEF"
elif [ -s "$BACKUP" ]; then
  echo "[FALLBACK: last brief]"
  head -n 22 "$BACKUP"
else
  git -C "$REPO" status -s 2>/dev/null || true
fi
