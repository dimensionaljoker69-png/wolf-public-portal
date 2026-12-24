from pathlib import Path
#!/usr/bin/env python3
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
# W.O.L.F. Four-Generation Family Hall & Lineage Builder
# Zero-Placeholder Production Script

import json
import os
import re
import shutil
import sqlite3
from datetime import datetime
from datetime import timezone

REPO_DIR = os.path.expanduser("~/git_prod/Zeus")
ASSETS_DIR = os.path.join(REPO_DIR, "assets", "family")
MANIFEST_PATH = os.path.join(REPO_DIR, "family_manifest.json")
HTML_PATH = os.path.join(REPO_DIR, "memorial.html")
BACKUP_PATH = os.path.join(REPO_DIR, "memorial_flame_backup.html")

SQLITE_CANDIDATES = [
    os.path.expanduser("~/family_lineage.sqlite"),
    os.path.expanduser("~/wolf_lineage/family_lineage.sqlite"),
    os.path.join(REPO_DIR, "family_lineage.sqlite"),
]

GEDCOM_CANDIDATES = [
    os.path.expanduser("~/shaffer_doll_lineage.ged"),
    os.path.expanduser("~/wolf_lineage/shaffer_doll_lineage.ged"),
    os.path.join(REPO_DIR, "shaffer_doll_lineage.ged"),
]

def _load_excluded_names():
    p = Path(REPO_DIR) / ".wolf_lineage_blocklist.json"
    if not p.exists(): return set()
    return {str(x).strip().lower() for x in json.loads(p.read_text(encoding="utf-8")).get("excluded_names", [])}
EXCLUDED_FAMILY_NAMES = _load_excluded_names()
CORE_FAMILY = [
  {
        "id": "paternal-grandfather",
        "name": "Shaffer Grandfather",
        "title": "Paternal Root • Shaffer Bloodline",
        "relation": "Grandfather",
        "generation": 1,
        "gen_roman": "GEN I",
        "status": "eternal",
        "dates": "Paternal Roots",
        "media": "",
        "fallback_initials": "SG",
        "motto": "Deep roots hold the ridge when the wind turns fierce.",
        "tribute": "Patriarchal root of the Shaffer line whose endurance, work ethic, and spirit carry forward through his children and grandchildren.",
        "parents": [],
    },
  {
        "id": "paternal-grandmother",
        "name": "Shaffer Grandmother",
        "title": "Paternal Root • Heart of the Old Line",
        "relation": "Grandmother",
        "generation": 1,
        "gen_roman": "GEN I",
        "status": "eternal",
        "dates": "Paternal Roots",
        "media": "",
        "fallback_initials": "SM",
        "motto": "Kindness and grit woven into every generation.",
        "tribute": "Matriarchal anchor of the Shaffer branch, remembered with gratitude and honor in the Hall of Roots.",
        "parents": [],
    },
  {
        "id": "grady-bryant-cox",
        "name": "Grady Bryant Cox",
        "title": "Maternal Grandfather - Cox Bloodline",
        "relation": "Maternal Grandfather",
        "generation": 1,
        "gen_roman": "GEN I",
        "status": "eternal",
        "dates": "Maternal Roots",
        "media": "",
        "fallback_initials": "GBC",
        "motto": "Steady hands and quiet devotion anchor the generations.",
        "tribute": "Maternal grandfather and husband of Wilma Pearl Cox, honored with an Eternal Flame at the foundation of Melissa Shaffer's family line.",
        "parents": [],
    },
  {
        "id": "wilma-pearl-cox",
        "name": "Wilma Pearl Cox (née Thrasher)",
        "title": "Maternal Grandmother - Thrasher-Cox Roots",
        "relation": "Maternal Grandmother",
        "generation": 1,
        "gen_roman": "GEN I",
        "status": "eternal",
        "dates": "Maternal Roots",
        "media": "",
        "fallback_initials": "WPC",
        "motto": "Love and grace carried from one generation to the next.",
        "tribute": "Maternal grandmother (née Thrasher) and wife of Grady Bryant Cox, honored with an Eternal Flame as the guiding heart of Melissa Shaffer's line.",
        "parents": [],
    },
  {
        "id": "richard-lowel-shaffer",
        "name": "Richard Lowel Shaffer",
        "title": "Patriarch & Foundation Stone",
        "relation": "Father",
        "generation": 2,
        "gen_roman": "GEN II",
        "status": "eternal",
        "dates": "In Eternal Memory",
        "media": "",
        "fallback_initials": "RLS",
        "motto": "Stand solid, work with your hands, and leave the ground stronger than you found it.",
        "tribute": "The inaugural pillar of the W.O.L.F. Hall. His grit, humor, and quiet strength laid the bedrock for every branch that followed.",
        "parents": ["paternal-grandfather", "paternal-grandmother"],
    },
  {
        "id": "melissa-shaffer",
        "name": "Melissa Shaffer",
        "title": "Mother & Heart of the Family",
        "relation": "Mother",
        "generation": 2,
        "gen_roman": "GEN II",
        "status": "living",
        "dates": "Georgia - Living Torch",
        "media": "",
        "fallback_initials": "MS",
        "motto": "Family stays anchored no matter how loud the storm gets.",
        "tribute": "Daughter of Grady Bryant Cox and Wilma Pearl Cox (née Thrasher), wife of Richard Lowel Shaffer, and the steady heart binding the generations together.",
        "parents": ["grady-bryant-cox", "wilma-pearl-cox"],
    },
  {
        "id": "ian-shaffer",
        "name": "Ian Shaffer",
        "title": "Brother-in-Arms & High-Canopy Climber",
        "relation": "Brother",
        "generation": 3,
        "gen_roman": "GEN III",
        "status": "living",
        "dates": "Living Torch",
        "media": "",
        "fallback_initials": "IS",
        "motto": "Trust the rope, trust your brother, finish the cut.",
        "tribute": "From running fiber optics lines to high-rigging commercial tree work side by side, Ian represents brotherhood tested in real steel and timber.",
        "parents": ["richard-lowel-shaffer", "melissa-shaffer"],
    },
  {
        "id": "anandaji-shaffer",
        "name": "Anandaji Shaffer",
        "title": "Dimensional Joker • W.O.L.F. Architect & Father",
        "relation": "Self / Father",
        "generation": 3,
        "gen_roman": "GEN III",
        "status": "living",
        "dates": "Born April 22, 1977",
        "media": "",
        "fallback_initials": "AS",
        "motto": "All life is paramount. Build open tools, protect the pack, and never quit.",
        "tribute": "Climber, systems architect, builder of the W.O.L.F. Citadel, and father dedicated to leaving his sons a living blueprint of resilience and love.",
        "parents": ["richard-lowel-shaffer", "melissa-shaffer"],
    },
  {
        "id": "christine-l-shaffer",
        "name": "Christine L. 'Christi' Shaffer",
        "title": "Beloved Wife, Mother & Guiding Sparrow",
        "relation": "Wife & Mother",
        "generation": 3,
        "gen_roman": "GEN III",
        "status": "eternal",
        "dates": "Passed April 8, 2026 • #weare6",
        "media": "",
        "fallback_initials": "CLS",
        "motto": "Two sparrows in a hurricane—never flying alone.",
        "tribute": "Soulmate, mother, and heart of our dream to travel and help people in need. Her love, music, and fierce loyalty live on in every branch of this tree.",
        "parents": [],
    },
  {
        "id": "hoshkay-lowell-shaffer",
        "name": "Hoshkay Lowell Shaffer",
        "title": "Firstborn Star & Eternal Spark",
        "relation": "Son",
        "generation": 4,
        "gen_roman": "GEN IV",
        "status": "eternal",
        "dates": "Passed November 23, 2011 • #weare6",
        "media": "",
        "fallback_initials": "HLS",
        "motto": "Forever part of the six, forever lighting the path forward.",
        "tribute": "Our firstborn son whose memory ignites the W.O.L.F. code and reminds us every single day why every life carries infinite worth.",
        "parents": ["anandaji-shaffer", "christine-l-shaffer"],
    },
  {
        "id": "huemito-shaffer",
        "name": "Huemito",
        "title": "Son & Vanguard of the Pack",
        "relation": "Son",
        "generation": 4,
        "gen_roman": "GEN IV",
        "status": "living",
        "dates": "Living Torch",
        "media": "",
        "fallback_initials": "HM",
        "motto": "Carry the name forward with courage and clarity.",
        "tribute": "Part of the living brotherhood carrying the Shaffer spirit, curiosity, and strength into the next era.",
        "parents": ["anandaji-shaffer", "christine-l-shaffer"],
    },
  {
        "id": "kaedyn-shaffer",
        "name": "Kaedyn",
        "title": "Son, Tactician & Arena Challenger",
        "relation": "Son",
        "generation": 4,
        "gen_roman": "GEN IV",
        "status": "living",
        "dates": "Living Torch",
        "media": "",
        "fallback_initials": "KD",
        "motto": "Think three moves ahead on the board and in life.",
        "tribute": "Chess strategist, first tester of the Citadel worlds, and sharp mind keeping the whole family on its toes.",
        "parents": ["anandaji-shaffer", "christine-l-shaffer"],
    },
  {
        "id": "kyler-shaffer",
        "name": "Kyler",
        "title": "Son & Rising Flame",
        "relation": "Son",
        "generation": 4,
        "gen_roman": "GEN IV",
        "status": "living",
        "dates": "Living Torch",
        "media": "",
        "fallback_initials": "KL",
        "motto": "Stay true, stay strong, stand by your brothers.",
        "tribute": "A vital branch of the brotherhood, growing with heart, grit, and loyalty.",
        "parents": ["anandaji-shaffer", "christine-l-shaffer"],
    },
  {
        "id": "hendrix-shaffer",
        "name": "Hendrix",
        "title": "Son & Youngest Torchbearer",
        "relation": "Son",
        "generation": 4,
        "gen_roman": "GEN IV",
        "status": "living",
        "dates": "Living Torch",
        "media": "",
        "fallback_initials": "HX",
        "motto": "Bright spirit, fearless curiosity.",
        "tribute": "The youngest spark of the brotherhood, surrounded by the love of his brothers, his father, and the eternal light watching over him.",
        "parents": ["anandaji-shaffer", "christine-l-shaffer"],
    },
  {
        "id": "aila-shaffer-cox",
        "name": "Aila Shaffer-Cox",
        "title": "Niece - Next Generation",
        "relation": "Niece",
        "generation": 4,
        "gen_roman": "GEN IV",
        "status": "living",
        "dates": "Next Generation",
        "media": "",
        "fallback_initials": "AR",
        "motto": "Light of the next generation.",
        "tribute": "Beloved niece and part of the next generation carrying our family bond and light forward.",
        "parents": [],
    },
  {
        "id": "ethan-shaffer-cox",
        "name": "Ethan Shaffer-Cox",
        "title": "Nephew - Next Generation",
        "relation": "Nephew",
        "generation": 4,
        "gen_roman": "GEN IV",
        "status": "living",
        "dates": "Next Generation",
        "media": "",
        "fallback_initials": "ER",
        "motto": "Carrying the family fire forward.",
        "tribute": "Beloved nephew and part of the next generation carrying our family bond and strength forward.",
        "parents": [],
    }
]


def load_lineage_records():
    records = []
    for db_path in SQLITE_CANDIDATES:
        if os.path.exists(db_path):
            try:
                conn = sqlite3.connect(db_path)
                cur = conn.cursor()
                cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = [r[0] for r in cur.fetchall()]
                target = next((t for t in tables if any(k in t.lower() for k in ("indiv", "person", "lineage"))), None)
                if target:
                    cur.execute(f"PRAGMA table_info({target})")
                    cols = [r[1] for r in cur.fetchall()]
                    cur.execute(f"SELECT * FROM {target} LIMIT 60")
                    for row in cur.fetchall():
                        item = dict(zip(cols, row))
                        name = str(
                            item.get("name")
                            or item.get("full_name")
                            or f"{item.get('given_name', '')} {item.get('surname', '')}".strip()
                        ).strip()
                        if name:
                            records.append({
                                "name": name,
                                "birth": str(item.get("birth_date") or item.get("birth") or ""),
                                "death": str(item.get("death_date") or item.get("death") or ""),
                                "notes": str(item.get("notes") or item.get("place") or "Shaffer-Doll Lineage SQLite"),
                            })
                conn.close()
                if records:
                    return records
            except Exception:
                pass

    for ged_path in GEDCOM_CANDIDATES:
        if os.path.exists(ged_path):
            try:
                with open(ged_path, "r", encoding="utf-8", errors="ignore") as f:
                    current = None
                    tag_ctx = ""
                    for raw_line in f:
                        line = raw_line.strip()
                        if line.startswith("0 ") and line.endswith(" INDI"):
                            if current and current.get("name"):
                                records.append(current)
                            current = {"name": "", "birth": "", "death": "", "notes": "Shaffer-Doll GEDCOM Archive"}
                            tag_ctx = ""
                        elif current is not None:
                            if line.startswith("1 NAME "):
                                current["name"] = re.sub(r"/", "", line[7:]).strip()
                            elif line.startswith("1 BIRT"):
                                tag_ctx = "BIRT"
                            elif line.startswith("1 DEAT"):
                                tag_ctx = "DEAT"
                            elif line.startswith("2 DATE "):
                                if tag_ctx == "BIRT":
                                    current["birth"] = line[7:].strip()
                                elif tag_ctx == "DEAT":
                                    current["death"] = line[7:].strip()
                    if current and current.get("name"):
                        records.append(current)
                if records:
                    return records
            except Exception:
                pass
    return records


def build():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    if os.path.exists(HTML_PATH) and not os.path.exists(BACKUP_PATH):
        shutil.copy2(HTML_PATH, BACKUP_PATH)

    archive_records = load_lineage_records()
    manifest = {
        "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
        "updated_utc": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "hall_title": "W.O.L.F. Hall of Family Lineage & Eternal Flame",
        "family_creed": "All life is paramount. Four generations of roots, living torches, and eternal stars.",
        "members": CORE_FAMILY,
        "gedcom_archive": archive_records,
        "accounts_7": [
            {"id": 1, "label": "Lame Duck", "role": "account_tribute", "avatar_path": None},
            {"id": 2, "label": "LD", "role": "account_tribute", "avatar_path": None},
            {"id": 3, "label": "little d", "role": "account_tribute", "avatar_path": None},
            {"id": 4, "label": "OG", "role": "account_tribute", "avatar_path": None},
            {"id": 5, "label": "Enigma", "role": "account_tribute", "avatar_path": None},
            {"id": 6, "label": "Mirror", "role": "account_tribute", "avatar_path": None},
            {"id": 7, "label": "You", "role": "active_seat_tribute", "avatar_path": None},
        ],
        "lore_layers": {
            "branch": "NiGi/Nijii",
            "line": "La&#39;ala (Tassida Rebus)",
            "arc": "Mini-Legion -> Father Time",
        },
    }

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    manifest_json = json.dumps(manifest, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>W.O.L.F. Family Hall — Four Generations of Roots &amp; Flame</title>
<style>
  :root {{
    --bg-void: #080b0e;
    --bg-panel: #0e141a;
    --bg-card: #131b23;
    --border-dim: #1e2a36;
    --green-deep: #2f6f52;
    --green-torch: #479c74;
    --steel-blue: #4a6f8a;
    --gold-flame: #b59038;
    --crimson-ember: #8c1d24;
    --text-main: #d8e1e8;
    --text-muted: #8b9bb0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: var(--bg-void);
    color: var(--text-main);
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    line-height: 1.55;
    min-height: 100vh;
  }}
  nav.top-nav {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.75rem 1.25rem;
    background: #0a0f14;
    border-bottom: 1px solid var(--border-dim);
    font-size: 0.85rem;
  }}
  nav.top-nav a {{
    color: var(--green-torch);
    text-decoration: none;
    border: 1px solid var(--green-deep);
    padding: 0.3rem 0.75rem;
    border-radius: 6px;
  }}
  nav.top-nav a:hover {{
    background: var(--green-deep);
    color: var(--text-main);
  }}
  header {{
    background: radial-gradient(circle at top, #131d26 0%, var(--bg-void) 75%);
    border-bottom: 1px solid var(--border-dim);
    padding: 2rem 1.25rem 1.6rem;
    text-align: center;
  }}
  .sigil-banner {{
    font-size: 0.82rem;
    letter-spacing: 0.14em;
    color: var(--gold-flame);
    margin-bottom: 0.5rem;
  }}
  h1 {{
    font-size: clamp(1.65rem, 3.6vw, 2.45rem);
    font-weight: 700;
    letter-spacing: 0.04em;
  }}
  .creed {{
    max-width: 740px;
    margin: 0.65rem auto 1rem;
    color: var(--text-muted);
    font-size: 0.98rem;
  }}
  .legend-bar {{
    display: flex;
    justify-content: center;
    gap: 1rem;
    flex-wrap: wrap;
    font-size: 0.84rem;
    margin-top: 0.75rem;
  }}
  .legend-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.32rem 0.8rem;
    border-radius: 999px;
    background: var(--bg-panel);
    border: 1px solid var(--border-dim);
  }}
  .dot-living {{ width: 9px; height: 9px; border-radius: 50%; background: var(--green-torch); }}
  .dot-eternal {{ width: 9px; height: 9px; border-radius: 50%; background: var(--gold-flame); }}

  main {{
    max-width: 1220px;
    margin: 0 auto;
    padding: 1.5rem 1.25rem 3rem;
  }}
  .section-title {{
    font-size: 1.12rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--steel-blue);
    border-left: 3px solid var(--gold-flame);
    padding-left: 0.75rem;
    margin: 2rem 0 0.75rem;
  }}
  .tree-hint {{
    font-size: 0.85rem;
    color: var(--text-muted);
    margin-bottom: 0.75rem;
  }}
  .tree-wrap {{
    background: var(--bg-panel);
    border: 1px solid var(--border-dim);
    border-radius: 10px;
    padding: 1rem;
    overflow-x: auto;
  }}
  svg#familyTreeSvg {{
    width: 100%;
    min-width: 920px;
    height: 470px;
    display: block;
  }}
  .filter-bar {{
    display: flex;
    gap: 0.6rem;
    flex-wrap: wrap;
    margin: 1.25rem 0;
  }}
  .filter-btn {{
    background: var(--bg-panel);
    color: var(--text-main);
    border: 1px solid var(--border-dim);
    padding: 0.45rem 0.95rem;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.88rem;
  }}
  .filter-btn.active {{
    background: var(--green-deep);
    border-color: var(--green-torch);
  }}
  .hall-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 1.25rem;
  }}
  .member-card {{
    background: var(--bg-card);
    border-radius: 10px;
    padding: 1.2rem;
    border: 1px solid var(--border-dim);
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    transition: transform 0.18s ease, border-color 0.18s ease;
  }}
  .member-card:hover {{ transform: translateY(-2px); }}
  .member-card.living {{ border-top: 3px solid var(--green-torch); }}
  .member-card.eternal {{ border-top: 3px solid var(--gold-flame); }}

  .card-top {{
    display: flex;
    gap: 0.95rem;
    align-items: center;
  }}
  .portrait-frame {{
    width: 82px;
    height: 82px;
    border-radius: 10px;
    overflow: hidden;
    flex-shrink: 0;
    position: relative;
    background: #0a0f14;
    border: 1px solid var(--border-dim);
  }}
  .living .portrait-frame {{ border-color: var(--green-deep); }}
  .eternal .portrait-frame {{ border-color: var(--gold-flame); }}
  .portrait-frame img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}
  .crest-svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .member-name {{ font-size: 1.08rem; font-weight: 700; }}
  .member-role {{ font-size: 0.82rem; color: var(--steel-blue); }}
  .member-dates {{ font-size: 0.78rem; color: var(--text-muted); margin-top: 0.15rem; }}

  .badge-row {{
    display: flex;
    gap: 0.4rem;
    flex-wrap: wrap;
    margin-bottom: 0.2rem;
  }}
  .status-tag {{
    display: inline-block;
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 0.16rem 0.5rem;
    border-radius: 4px;
  }}
  .living .status-tag {{ background: rgba(47, 111, 82, 0.25); color: var(--green-torch); }}
  .eternal .status-tag {{ background: rgba(181, 144, 56, 0.2); color: var(--gold-flame); }}
  .gen-tag {{
    font-size: 0.7rem;
    padding: 0.16rem 0.5rem;
    border-radius: 4px;
    background: rgba(74, 111, 138, 0.2);
    color: var(--steel-blue);
  }}

  .motto {{
    font-style: italic;
    font-size: 0.88rem;
    color: #c2cedb;
    border-left: 2px solid var(--steel-blue);
    padding-left: 0.65rem;
  }}
  .tribute-text {{ font-size: 0.9rem; color: var(--text-muted); flex-grow: 1; }}
  .card-actions {{
    display: flex;
    gap: 0.5rem;
  }}
  .candle-btn, .photo-btn {{
    background: var(--bg-panel);
    border: 1px solid var(--border-dim);
    color: var(--text-main);
    padding: 0.45rem 0.7rem;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.82rem;
  }}
  .candle-btn {{
    flex-grow: 1;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .candle-btn:hover {{ border-color: var(--gold-flame); }}
  .photo-btn:hover {{ border-color: var(--steel-blue); }}

  .guestbook {{
    background: var(--bg-panel);
    border: 1px solid var(--border-dim);
    border-radius: 10px;
    padding: 1.25rem;
    margin-top: 1rem;
  }}
  .gb-form {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.75rem;
    margin-bottom: 1rem;
  }}
  .gb-form input, .gb-form select, .gb-form textarea {{
    background: var(--bg-void);
    border: 1px solid var(--border-dim);
    color: var(--text-main);
    padding: 0.55rem 0.75rem;
    border-radius: 6px;
    font-family: inherit;
    font-size: 0.9rem;
  }}
  .gb-form textarea {{ grid-column: 1 / -1; min-height: 76px; }}
  .gb-submit {{
    grid-column: 1 / -1;
    background: var(--green-deep);
    color: var(--text-main);
    border: 1px solid var(--green-torch);
    padding: 0.6rem 1rem;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
  }}
  .gb-entry {{
    border-top: 1px solid var(--border-dim);
    padding: 0.75rem 0;
    font-size: 0.9rem;
  }}
  .gb-meta {{ color: var(--gold-flame); font-size: 0.8rem; margin-bottom: 0.25rem; }}
  footer {{
    text-align: center;
    padding: 1.5rem;
    color: var(--text-muted);
    font-size: 0.82rem;
    border-top: 1px solid var(--border-dim);
  }}
  @media (max-width: 640px) {{
    .gb-form {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<nav class="top-nav">
  <span style="color:var(--text-muted);">W.O.L.F. Public Portal</span>
  <a href="index.html">← Enter Citadel &amp; Portal</a>
</nav>

<header>
  <div class="sigil-banner cosmic-oak-backdrop">🌀🧬🙃☯️🫠🧬🌀#I8A🍎 • SHAFFER-COX &amp; SHAFFER LINEAGE • ETERNAL FLAME</div>
  <h1>W.O.L.F. Hall of Family &amp; Roots</h1>
  <p class="creed">All life is paramount. Four generations of roots, living torches, and eternal stars—who we are, where we come from, and the love that binds our family.</p>
  <div class="legend-bar">
    <span class="legend-pill"><span class="dot-living"></span> Living Torch (Active Branch)</span>
    <span class="legend-pill"><span class="dot-eternal"></span> Eternal Flame (In Remembrance)</span>
  </div>
</header>

<main>
  <h2 class="section-title">Four-Generation Family Tree</h2>
  <p class="tree-hint">Tap any family member on the tree to highlight their bloodline and jump straight to their tribute plaque.</p>
  <div class="tree-wrap">
    <svg id="familyTreeSvg" viewBox="0 0 980 470" aria-label="Four-Generation Shaffer-Cox and Shaffer Family Tree"></svg>
  </div>

  <h2 class="section-title">Living Torches &amp; Eternal Tributes</h2>
  <div class="filter-bar">
    <button class="filter-btn active" data-filter="all">All Generations</button>
    <button class="filter-btn" data-filter="roots">Roots &amp; Pillars (Gen I–II)</button>
    <button class="filter-btn" data-filter="living">Living Torches</button>
    <button class="filter-btn" data-filter="eternal">Eternal Flames</button>
    <button class="filter-btn" data-filter="gen4">The Sons (Gen IV)</button>
  </div>
  <div class="hall-grid" id="hallGrid"></div>

  <div id="archiveSection" style="display:none;">
    <h2 class="section-title">Shaffer-Doll GEDCOM Lineage Archive</h2>
    <div class="tree-wrap" id="archiveList"></div>
  </div>

  <h2 class="section-title">Inscribe a Family Memory or Blessing</h2>
  <div class="guestbook">
    <form class="gb-form" id="gbForm">
      <input type="text" id="gbAuthor" placeholder="Your Name (e.g., Mom, Ian, Kaedyn)" required>
      <select id="gbTarget"></select>
      <textarea id="gbMessage" placeholder="Share a story, memory, or blessing for the family..." required></textarea>
      <button type="submit" class="gb-submit">Inscribe in Family Hall</button>
    </form>
    <div id="gbEntries"></div>
  </div>
</main>

<footer>
  W.O.L.F. Public Portal • #weare6 • 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
</footer>

<script>
const FAMILY_DATA = {manifest_json};

const COORDS = {{
  "paternal-grandfather": {{ x: 140, y: 55 }},
  "paternal-grandmother": {{ x: 340, y: 55 }},
  "ethan-shaffer-cox": {{ x: 640, y: 55 }},
  "aila-shaffer-cox": {{ x: 840, y: 55 }},
  "richard-lowel-shaffer": {{ x: 240, y: 170 }},
  "melissa-shaffer": {{ x: 740, y: 170 }},
  "ian-shaffer": {{ x: 150, y: 290 }},
  "anandaji-shaffer": {{ x: 420, y: 290 }},
  "christine-l-shaffer": {{ x: 660, y: 290 }},
  "hoshkay-lowell-shaffer": {{ x: 110, y: 415 }},
  "huemito-shaffer": {{ x: 300, y: 415 }},
  "kaedyn-shaffer": {{ x: 490, y: 415 }},
  "kyler-shaffer": {{ x: 680, y: 415 }},
  "hendrix-shaffer": {{ x: 870, y: 415 }}
}};

const LINK_PAIRS = [
  ["paternal-grandfather", "richard-lowel-shaffer"],
  ["paternal-grandmother", "richard-lowel-shaffer"],
  ["ethan-shaffer-cox", "melissa-shaffer"],
  ["aila-shaffer-cox", "melissa-shaffer"],
  ["richard-lowel-shaffer", "ian-shaffer"],
  ["melissa-shaffer", "ian-shaffer"],
  ["richard-lowel-shaffer", "anandaji-shaffer"],
  ["melissa-shaffer", "anandaji-shaffer"],
  ["anandaji-shaffer", "christine-l-shaffer"],
  ["anandaji-shaffer", "hoshkay-lowell-shaffer"],
  ["christine-l-shaffer", "hoshkay-lowell-shaffer"],
  ["anandaji-shaffer", "huemito-shaffer"],
  ["christine-l-shaffer", "huemito-shaffer"],
  ["anandaji-shaffer", "kaedyn-shaffer"],
  ["christine-l-shaffer", "kaedyn-shaffer"],
  ["anandaji-shaffer", "kyler-shaffer"],
  ["christine-l-shaffer", "kyler-shaffer"],
  ["anandaji-shaffer", "hendrix-shaffer"],
  ["christine-l-shaffer", "hendrix-shaffer"]
];

function buildCrestSVG(member) {{
  const accent = member.status === "eternal" ? "#b59038" : "#479c74";
  const ring = member.status === "eternal" ? "#8c1d24" : "#2f6f52";
  return `
    <svg class="crest-svg" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
      <rect width="100" height="100" fill="#0a0f14"/>
      <polygon points="50,6 90,28 90,72 50,94 10,72 10,28" fill="#101820" stroke="${{ring}}" stroke-width="2"/>
      <circle cx="50" cy="50" r="32" fill="none" stroke="${{accent}}" stroke-width="1.5" stroke-dasharray="4 3"/>
      <text x="50" y="48" text-anchor="middle" fill="${{accent}}" font-size="18" font-weight="700" font-family="sans-serif">${{member.fallback_initials}}</text>
      <text x="50" y="66" text-anchor="middle" fill="#8b9bb0" font-size="9" letter-spacing="1.5" font-family="sans-serif">${{member.gen_roman}}</text>
    </svg>
  `;
}}

function renderTree(highlightId = null) {{
  const svg = document.getElementById("familyTreeSvg");
  const genLabels = [
    {{ y: 20, text: "GEN I • GRANDPARENTS (SHAFFER & SHAFFER-COX ROOTS)" }},
    {{ y: 135, text: "GEN II • PARENTS (PILLARS)" }},
    {{ y: 255, text: "GEN III • VANGUARD" }},
    {{ y: 380, text: "GEN IV • THE SONS" }}
  ];

  let bg = genLabels.map(g =>
    `<text x="14" y="${{g.y}}" fill="#4a6f8a" font-size="10" font-weight="700" letter-spacing="1.2">${{g.text}}</text>`
  ).join("");

  let lines = "";
  LINK_PAIRS.forEach(([a, b]) => {{
    const p1 = COORDS[a];
    const p2 = COORDS[b];
    if (!p1 || !p2) return;
    const isUnion = (a === "anandaji-shaffer" && b === "christine-l-shaffer");
    const isActive = highlightId && (a === highlightId || b === highlightId);
    const stroke = isActive ? "#479c74" : (isUnion ? "#b59038" : "#263645");
    const width = isActive ? 3 : (isUnion ? 2.4 : 1.4);
    lines += `<line x1="${{p1.x}}" y1="${{p1.y}}" x2="${{p2.x}}" y2="${{p2.y}}" stroke="${{stroke}}" stroke-width="${{width}}" />`;
  }});

  let nodes = "";
  FAMILY_DATA.members.forEach(m => {{
    const pt = COORDS[m.id];
    if (!pt) return;
    const isSelected = m.id === highlightId;
    const stroke = isSelected ? "#d8e1e8" : (m.status === "eternal" ? "#b59038" : "#479c74");
    const label = m.name.replace(" • Shaffer Matriarch", "").split(" ").slice(0, 2).join(" ");
    nodes += `
      <g style="cursor:pointer" onclick="focusMember('${{m.id}}')">
        <rect x="${{pt.x - 76}}" y="${{pt.y - 23}}" width="152" height="46" rx="8" fill="#131b23" stroke="${{stroke}}" stroke-width="${{isSelected ? 2.6 : 1.8}}" />
        <text x="${{pt.x}}" y="${{pt.y - 3}}" text-anchor="middle" fill="#d8e1e8" font-size="11.5" font-weight="700">${{label}}</text>
        <text x="${{pt.x}}" y="${{pt.y + 13}}" text-anchor="middle" fill="${{stroke}}" font-size="9.5">${{m.relation}}</text>
      </g>
    `;
  }});

  svg.innerHTML = bg + lines + nodes;
}}

function focusMember(id) {{
  renderTree(id);
  const el = document.getElementById("card-" + id);
  if (el) {{
    el.scrollIntoView({{ behavior: "smooth", block: "center" }});
    el.style.borderColor = "#b59038";
    setTimeout(() => {{ el.style.borderColor = ""; }}, 1800);
  }}
}}

function getCandleCount(id) {{
  return parseInt(localStorage.getItem("wolf_hall_light_" + id) || "1", 10);
}}

function lightTorch(id) {{
  const next = getCandleCount(id) + 1;
  localStorage.setItem("wolf_hall_light_" + id, String(next));
  const span = document.getElementById("count-" + id);
  if (span) span.textContent = next;
}}

function previewLocalPhoto(memberId, inputEl) {{
  const file = inputEl.files && inputEl.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = function(ev) {{
    const dataUrl = ev.target.result;
    try {{
      localStorage.setItem("wolf_hall_preview_" + memberId, dataUrl);
    }} catch (e) {{}}
    const frame = document.getElementById("frame-" + memberId);
    if (frame) {{
      frame.innerHTML = `<img src="${{dataUrl}}" alt="Preview">`;
    }}
  }};
  reader.readAsDataURL(file);
}}

function renderCards(filter = "all") {{
  const grid = document.getElementById("hallGrid");
  const filtered = FAMILY_DATA.members.filter(m => {{
    if (filter === "roots") return m.generation <= 2;
    if (filter === "living") return m.status === "living";
    if (filter === "eternal") return m.status === "eternal";
    if (filter === "gen4") return m.generation === 4;
    return true;
  }});

  grid.innerHTML = filtered.map(m => {{
    const badge = m.status === "eternal" ? "Eternal Flame" : "Living Torch";
    const actionLabel = m.status === "eternal" ? "Light Eternal Flame" : "Send Strength & Honor";
    const savedPreview = localStorage.getItem("wolf_hall_preview_" + m.id);
    const imgSrc = savedPreview || m.media;
    const crestEncoded = encodeURIComponent(buildCrestSVG(m));

    return `
      <article class="member-card ${{m.status}}" id="card-${{m.id}}">
        <div class="card-top">
          <div class="portrait-frame" id="frame-${{m.id}}">
            <img src="${{imgSrc}}" alt="${{m.name}}" onerror="this.onerror=null; this.src='data:image/svg+xml;utf8,${{crestEncoded}}';">
          </div>
          <div>
            <div class="badge-row">
              <span class="status-tag">${{badge}}</span>
              <span class="gen-tag">${{m.gen_roman}}</span>
            </div>
            <div class="member-name">${{m.name}}</div>
            <div class="member-role">${{m.title}}</div>
            <div class="member-dates">${{m.dates}}</div>
          </div>
        </div>
        <div class="motto">"${{m.motto}}"</div>
        <p class="tribute-text">${{m.tribute}}</p>
        <div class="card-actions">
          <button class="candle-btn" onclick="lightTorch('${{m.id}}')">
            <span>${{actionLabel}}</span>
            <strong id="count-${{m.id}}">${{getCandleCount(m.id)}}</strong>
          </button>
          <label class="photo-btn" title="Preview a photo from your device">
            Test Photo
            <input type="file" accept="image/*" style="display:none" onchange="previewLocalPhoto('${{m.id}}', this)">
          </label>
        </div>
      </article>
    `;
  }}).join("");
}}

function setupGuestbook() {{
  const select = document.getElementById("gbTarget");
  select.innerHTML = `<option value="Whole Family">To: The Entire Shaffer Family</option>` +
    FAMILY_DATA.members.map(m => `<option value="${{m.name}}">To: ${{m.name}}</option>`).join("");

  const renderEntries = () => {{
    const entries = JSON.parse(localStorage.getItem("wolf_hall_guestbook") || "[]");
    const box = document.getElementById("gbEntries");
    if (!entries.length) {{
      box.innerHTML = `<p style="color:var(--text-muted);font-size:0.86rem;">No family inscriptions yet. Have Mom or Ian leave the first note.</p>`;
      return;
    }}
    box.innerHTML = entries.map(e => `
      <div class="gb-entry">
        <div class="gb-meta">${{e.author}} → ${{e.target}} • ${{e.date}}</div>
        <div>${{e.message}}</div>
      </div>
    `).join("");
  }};

  document.getElementById("gbForm").addEventListener("submit", ev => {{
    ev.preventDefault();
    const author = document.getElementById("gbAuthor").value.trim();
    const target = document.getElementById("gbTarget").value;
    const message = document.getElementById("gbMessage").value.trim();
    if (!author || !message) return;
    const entries = JSON.parse(localStorage.getItem("wolf_hall_guestbook") || "[]");
    entries.unshift({{ author, target, message, date: new Date().toLocaleDateString() }});
    localStorage.setItem("wolf_hall_guestbook", JSON.stringify(entries));
    ev.target.reset();
    renderEntries();
  }});

  renderEntries();
}}

document.querySelectorAll(".filter-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    renderCards(btn.dataset.filter);
  }});
}});

if (FAMILY_DATA.gedcom_archive && FAMILY_DATA.gedcom_archive.length) {{
  document.getElementById("archiveSection").style.display = "block";
  document.getElementById("archiveList").innerHTML = FAMILY_DATA.gedcom_archive.map(r =>
    `<div style="padding:0.4rem 0;border-bottom:1px solid #1e2a36;font-size:0.86rem;"><strong>${{r.name}}</strong> ${{r.birth ? "• b. " + r.birth : ""}} ${{r.death ? "• d. " + r.death : ""}} <span style="color:#8b9bb0">(${{r.notes}})</span></div>`
  ).join("");
}}

renderTree();
renderCards("all");
setupGuestbook();
</script>

""" + r"""
<style>
  .eternal-flame-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.6px;
    color: #f3d78a;
    background: rgba(140, 29, 36, 0.28);
    border: 1px solid rgba(181, 144, 56, 0.6);
  }
  .eternal-flame-wick {
    width: 9px;
    height: 14px;
    border-radius: 50% 50% 45% 45%;
    background: radial-gradient(circle at 50% 65%, #fff7d6 0%, #f59e0b 55%, #8c1d24 100%);
    box-shadow: 0 0 12px rgba(245, 158, 11, 0.85);
    animation: wolfEternalFlicker 2.8s ease-in-out infinite;
  }
  @keyframes wolfEternalFlicker {
    0%, 100% { transform: scale(1) rotate(-2deg); opacity: 0.94; }
    50% { transform: scale(1.12) rotate(2deg); opacity: 1; }
  }
  .visitor-candle-dock {
    max-width: 1080px;
    margin: 28px auto 48px;
    padding: 20px;
    background: #0f151b;
    border: 1px solid rgba(181, 144, 56, 0.45);
    border-radius: 14px;
    color: #eef3f7;
  }
  .visitor-candle-dock h3 {
    color: #f3d78a;
    margin: 0 0 6px;
    font-size: 18px;
  }
  .visitor-candle-sub {
    color: #9bb0c1;
    font-size: 13px;
    margin: 0 0 14px;
  }
  .visitor-candle-form {
    display: grid;
    grid-template-columns: 235px 1fr auto;
    gap: 8px;
    margin-bottom: 14px;
  }
  @media (max-width: 680px) {
    .visitor-candle-form { grid-template-columns: 1fr; }
  }
  .visitor-candle-form select,
  .visitor-candle-form input {
    background: #080b0e;
    border: 1px solid #24323f;
    border-radius: 8px;
    padding: 10px 12px;
    color: #eef3f7;
    font-size: 13px;
  }
  .visitor-candle-btn {
    background: #b59038;
    color: #080b0e;
    border: none;
    border-radius: 8px;
    padding: 10px 16px;
    font-weight: 700;
    font-size: 13px;
    cursor: pointer;
  }
  .visitor-candle-btn:disabled {
    opacity: 0.55;
    cursor: not-allowed;
  }
  .visitor-candle-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 10px;
  }
  .visitor-candle-item {
    background: #080b0e;
    border: 1px solid rgba(181, 144, 56, 0.35);
    border-radius: 10px;
    padding: 11px 13px;
    font-size: 13px;
  }
  .visitor-candle-meta {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    font-size: 11px;
    color: #f3d78a;
    margin-bottom: 5px;
  }
  .visitor-candle-ttl {
    color: #479c74;
    font-weight: 600;
  }
</style>

<section class="visitor-candle-dock" aria-label="36-Hour Visitor Remembrance Candles">
  <h3>Light a 36-Hour Visitor Candle (1 Per Visit)</h3>
  <p class="visitor-candle-sub">
    Eternal Flames burn permanently for passed loved ones. Visitors may light one personal remembrance candle per visit, which stays lit for a 36-hour window before gently fading.
  </p>
  <form id="wolf-visit-candle-form" class="visitor-candle-form">
    <select id="wolf-candle-target" aria-label="Honoree">
      <option value="Christine L. &quot;Christi&quot; Shaffer">Christine L. &ldquo;Christi&rdquo; Shaffer</option>
      <option value="Hoshkay Lowell Shaffer">Hoshkay Lowell Shaffer (#weare6)</option>
      <option value="Richard Lowel Shaffer">Richard Lowel Shaffer</option>
      <option value="Grady Bryant Cox &amp; Wilma Pearl Cox">Grady Bryant &amp; Wilma Pearl Cox</option>
      <option value="All Passed Loved Ones">All Passed Loved Ones</option>
    </select>
    <input id="wolf-candle-note" maxlength="220" required placeholder="Leave a remembrance wish (stays lit for 36 hours)..." />
    <button id="wolf-candle-submit" class="visitor-candle-btn" type="submit">Light 36h Candle</button>
  </form>
  <div id="wolf-visit-status" class="visitor-candle-sub" aria-live="polite"></div>
  <div id="wolf-visitor-candles" class="visitor-candle-grid"></div>
</section>

<script>
(function () {
  const STORAGE_KEY = "wolf_memorial_36h_candles_v1";
  const VISIT_KEY = "wolf_memorial_visit_candle_lit_v1";
  const WINDOW_MS = 36 * 60 * 60 * 1000;

  function esc(v) {
    return String(v ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function loadActiveCandles() {
    const now = Date.now();
    let raw = [];
    try { raw = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); } catch (_) { raw = []; }
    const active = raw.filter(c => c && typeof c.expiresAt === "number" && c.expiresAt > now);
    if (active.length !== raw.length) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(active));
    }
    return active;
  }

  function formatRemaining(ms) {
    const totalMins = Math.max(1, Math.floor(ms / 60000));
    const hrs = Math.floor(totalMins / 60);
    const mins = totalMins % 60;
    return hrs + "h " + mins + "m left";
  }

  function syncVisitLock() {
    const btn = document.getElementById("wolf-candle-submit");
    const status = document.getElementById("wolf-visit-status");
    const litThisVisit = sessionStorage.getItem(VISIT_KEY) === "1";
    if (btn) btn.disabled = litThisVisit;
    if (status) {
      status.textContent = litThisVisit
        ? "Your candle for this visit is lit and will burn for 36 hours."
        : "1 visitor candle available for this visit (36-hour burn window).";
    }
  }

  function renderVisitorCandles() {
    const container = document.getElementById("wolf-visitor-candles");
    if (!container) return;
    const now = Date.now();
    const active = loadActiveCandles();
    if (!active.length) {
      container.innerHTML = '<div class="visitor-candle-item">No temporary 36-hour visitor candles lit right now. Eternal Flames remain lit above.</div>';
      return;
    }
    container.innerHTML = active.map(c => `
      <div class="visitor-candle-item">
        <div class="visitor-candle-meta">
          <span><span class="eternal-flame-wick" style="display:inline-block;vertical-align:middle;margin-right:5px;"></span>${esc(c.target)}</span>
          <span class="visitor-candle-ttl">${esc(formatRemaining(c.expiresAt - now))}</span>
        </div>
        <div>${esc(c.note)}</div>
      </div>
    `).join("");
  }

  document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("wolf-visit-candle-form");
    if (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        if (sessionStorage.getItem(VISIT_KEY) === "1") return;
        const target = document.getElementById("wolf-candle-target").value;
        const noteEl = document.getElementById("wolf-candle-note");
        const note = noteEl.value.trim();
        if (!note) return;
        const now = Date.now();
        const active = loadActiveCandles();
        active.unshift({ target, note, litAt: now, expiresAt: now + WINDOW_MS });
        localStorage.setItem(STORAGE_KEY, JSON.stringify(active.slice(0, 60)));
        sessionStorage.setItem(VISIT_KEY, "1");
        noteEl.value = "";
        syncVisitLock();
        renderVisitorCandles();
      });
    }
    syncVisitLock();
    renderVisitorCandles();
  });
})();
</script>

<script src="/assets/wolf_human_loop.js" defer></script>
</body>
</html>
"""

    html = html.replace("Destiny Cox", "Destiny Doll")
    layers_panel = (
        '<details class="wolf-lore-layers" data-layer="nijii-nigi">'
        '<summary>Layers &amp; 7-Account Tribute (NiGi/Nijii)</summary>'
        '<p>Line: La&#39;ala (Tassida Rebus) &middot; Arc: Mini-Legion &rarr; Father Time</p>'
        '<p>Accounts: Lame Duck, LD, little d, OG, Enigma, Mirror, You</p>'
        '</details>'
    )
    if "</body>" in html and "wolf-lore-layers" not in html:
        html = html.replace("</body>", layers_panel + "\n</body>", 1)
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Built {HTML_PATH} and {MANIFEST_PATH} ({len(archive_records)} GEDCOM/SQLite records linked).")


if __name__ == "__main__":
    build()
