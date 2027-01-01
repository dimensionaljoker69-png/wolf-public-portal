from datetime import datetime
from pathlib import Path
import re
import shutil

ROOT = Path("/data/data/com.termux/files/home/wolf_public_portals/site_main/apps/sky_sentinel")
AUDIT_DIR = Path.home() / "wolf_audit" / f"sky_sentinel_safe_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
START_TAG = "/* WOLF_SKY_SAFE_POLISH_START */"
END_TAG = "/* WOLF_SKY_SAFE_POLISH_END */"

SAFE_CSS = f"""{START_TAG}
@layer wolf_polish {{
  html, body {{
    height: auto !important;
    min-height: 100%;
    overflow-x: clip !important;
    overflow-y: auto !important;
    -webkit-overflow-scrolling: touch;
  }}
  .wolf-dome-stage, #done-stage, #dome-stage {{
    min-height: 78vh;
    height: auto !important;
    overflow: visible !important;
  }}
  #dome-canvas {{
    touch-action: pan-y pinch-zoom !important;
    position: relative;
    z-index: 1;
  }}
  .wolf-sky-patch-layer, [data-wolf-patch-overlay] {{
    z-index: 30 !important;
  }}
  .hud-bottom, #human-contact-dock {{
    z-index: 20 !important;
  }}
  .hud-top, .guide-drawer, #drawer-dock {{
    z-index: 25 !important;
  }}
  #any-list-drawer {{
    z-index: 28 !important;
  }}
  .wolf-floating-pills {{
    z-index: 32 !important;
  }}
  .wolf-layers-bar {{
    z-index: 34 !important;
  }}
  button, [role="button"], summary, a {{
    touch-action: manipulation;
  }}
}}
{END_TAG}"""

def backup_file(path: Path) -> None:
    rel = path.relative_to(ROOT)
    dest = AUDIT_DIR / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dest)

def patch_css_file(path: Path) -> bool:
    raw = path.read_text(encoding="utf-8", errors="replace")
    backup_file(path)
    if START_TAG in raw and END_TAG in raw:
        updated = re.sub(rf"{re.escape(START_TAG)}.*?{re.escape(END_TAG)}", SAFE_CSS, raw, flags=re.S)
    else:
        updated = raw.rstrip() + "\n\n" + SAFE_CSS + "\n"
    if updated != raw:
        path.write_text(updated, encoding="utf-8")
        return True
    return False

def patch_index_html(path: Path) -> bool:
    raw = path.read_text(encoding="utf-8", errors="replace")
    backup_file(path)
    style_tag = f'<style id="wolf-sky-safe-polish">\n{SAFE_CSS}\n</style>'
    if 'id="wolf-sky-safe-polish"' in raw:
        updated = re.sub(r'<style id="wolf-sky-safe-polish">.*?</style>', style_tag, raw, flags=re.S)
    elif "</head>" in raw:
        updated = raw.replace("</head>", f"{style_tag}\n</head>", 1)
    else:
        return False
    if updated != raw:
        path.write_text(updated, encoding="utf-8")
        return True
    return False

def main() -> None:
    if not ROOT.exists():
        raise SystemExit(f"Missing {ROOT}")
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    changed = []
    index_path = ROOT / "index.html"
    if index_path.exists() and patch_index_html(index_path):
        changed.append(str(index_path.relative_to(ROOT)))
    patch_css = ROOT / "wolf_sky_patch.css"
    if patch_css.exists() and patch_css_file(patch_css):
        changed.append(str(patch_css.relative_to(ROOT)))
    print(f"Backup: {AUDIT_DIR}")
    print(f"Updated ({len(changed)}): {', '.join(changed) if changed else 'none'}")

if __name__ == "__main__":
    main()
