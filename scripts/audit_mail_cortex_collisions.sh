#!/usr/bin/env bash
set -euo pipefail

OUT="${1:-$HOME/wolf_staging_warehouse/mail_cortex_collision_report.txt}"
mkdir -p "$(dirname "$OUT")"

{
  echo "=== W.O.L.F. MAIL & BIG BRAIN COLLISION AUDIT ==="
  date -u +"UTC: %Y-%m-%dT%H:%M:%SZ"
  echo

  echo "--- 1. Active clasp / appsscript.json (excluding backups & dup archives) ---"
  find "$HOME/git_prod" "$HOME/wolf_staging_warehouse" -maxdepth 4 \
    \( -name '.clasp*.json' -o -name 'appsscript.json' \) \
    ! -path '*_backup_*' ! -path '*_dup_*' ! -path '*/archive/*' \
    | sort
  echo

  echo "--- 2. GmailApp / MailApp call sites (excluding backups & dup archives) ---"
  grep -rnE --exclude="mail_cortex_collision_report.txt" --exclude="audit_mail_cortex_collisions.sh" 'GmailApp|MailApp|sendEmail|createDraft|moveThreadsToTrash|moveThreadsToArchive' \
    "$HOME/git_prod" "$HOME/wolf_staging_warehouse" \
    --exclude-dir='*_backup_*' --exclude-dir='*_dup_*' --exclude-dir='archive' \
    2>/dev/null || true
  echo

  echo "--- 3. WOLF_BIG_BRAIN_REGISTRY & CORTEX_URL collisions ---"
  grep -rnE --exclude="mail_cortex_collision_report.txt" --exclude="audit_mail_cortex_collisions.sh" 'WOLF_BIG_BRAIN_REGISTRY|BIG_BRAIN_CORTEX|CORTEX_URL|WOLF_CORTEX_URL' \
    "$HOME/git_prod" "$HOME/wolf_staging_warehouse/appscripts" --exclude='mail_cortex_collision_report.txt' --exclude='audit_mail_cortex_collisions.sh' \
    2>/dev/null || true
} > "$OUT"

echo "Report written to: $OUT"
wc -l "$OUT"
