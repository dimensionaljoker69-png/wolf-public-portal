#!/usr/bin/env bash
set -euo pipefail

ROOT="$HOME/wolf_public_portals/site_main"
echo "=== [1/3] Fetching NOAA SWPC + NASA APOD telemetry ==="
python3 "$ROOT/scripts/fetch_sky_telemetry.py"

if [ -f "$ROOT/scripts/fetch_sky_reference_images.py" ]; then
  echo "=== [2/3] Fetching NOAA solar reference imagery ==="
  python3 "$ROOT/scripts/fetch_sky_reference_images.py" || echo "WARN: reference image refresh failed; keeping cached images"
else
  echo "=== [2/3] No reference image fetcher found; skipping ==="
fi

echo "=== [3/3] Re-indexing Sky Sentinel capture manifest ==="
python3 "$ROOT/scripts/index_sky_captures.py"

echo "=== SKY SENTINEL REFRESH COMPLETE ==="
ls -lh "$ROOT/apps/sky_sentinel/captures/swpc_live_summary.json" "$ROOT/apps/sky_sentinel/sky_captures_manifest.json"
