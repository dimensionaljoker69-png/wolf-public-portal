W.O.L.F. TORCH HANDOFF MANUAL
Signature: 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
Generated: 2026-12-29T00:14:50.448480+00:00

1. AUTHORITATIVE DATABASE
   - Primary SQLite store: /data/data/com.termux/files/home/wolf_remaster_work/media_catalog.db
   - Verify integrity: sqlite3 "/data/data/com.termux/files/home/wolf_remaster_work/media_catalog.db" "PRAGMA integrity_check;"

2. LOCAL PORTS & SERVICES
   - 8097: Cerberus local LLM endpoint
   - 8090 / 8787: Local deck / bridge listeners

3. EXPORTS & MANIFESTS
   - sheets_control_plane.json
   - matrix_lock_bundle.json
   - keepalive_report.json
   - sheets/program_registry_lock.csv
   - stem_deck.html
   - handoff_torch_manifest.json

4. MANUAL RE-AUTH BOUNDARIES (CANNOT SURVIVE UNATTENDED FOREVER)
   - API keys, OAuth tokens, and cloud billing/quotas must be rotated manually.
   - Android/Termux background daemons may stop after OS updates or power loss.
