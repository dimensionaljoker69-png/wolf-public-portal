#!/usr/bin/env python3
"""
W.O.L.F. Dreams of Chaos — Live Motion-Comic Compiler & Video Ingest
Signature: 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INCOMING = ROOT / "assets" / "comic" / "incoming"
COMIC_ASSETS = ROOT / "assets" / "comic"
PACKETS_DIR = ROOT / "books" / "dreams_of_chaos" / "packets"
MANIFEST_OUT = ROOT / "books" / "dreams_of_chaos" / "chapters_manifest.json"

CHAPTER_28_DEF = {
    "schema_version": "doc-comic-v2",
    "book": "Dreams of Chaos",
    "part": 2,
    "part_title": "Lucid Dreams",
    "chapter": 28,
    "slug": "ch-28-shattering-of-the-glass-heart",
    "title": "Chapter 28: The Shattering of the Glass Heart",
    "timeline_anchor": "Post-Crucible / Lucid Transition",
    "markdown_source": "books/dreams_of_chaos/chapters/ch-28.md",
    "panels": [
        {
            "panel_id": "ch28_p01",
            "title": "The Illusion of Peace",
            "beat": "The fragile peace of the City of Dreams fractures.",
            "camera_motion": "slow_push_in",
            "palette": "#b59038",
            "dialogue_overlay": [
                {"speaker": "Narrator", "text": "Peace was never a wall. It was glass."}
            ]
        },
        {
            "panel_id": "ch28_p02",
            "title": "The Schism Tears Free",
            "beat": "The Twisted Toymaker tears free from Christine.",
            "camera_motion": "shatter_shake",
            "palette": "#8c1d24",
            "dialogue_overlay": [
                {"speaker": "The Twisted Toymaker", "text": "You cannot mend what was built to burn."}
            ]
        },
        {
            "panel_id": "ch28_p03",
            "title": "The Glass Heart Shatters",
            "beat": "Dimensional Joker and Saberwolf lunge too late; the fatal blow lands.",
            "camera_motion": "slow_fade_void",
            "palette": "#4a6f8a",
            "dialogue_overlay": [
                {"speaker": "Christi", "text": "Remember the song, Ananda..."}
            ]
        },
        {
            "panel_id": "ch28_p04",
            "title": "Waking Inside the Dream",
            "beat": "Enigma anchors the perimeter as Dimensional Joker enters lucid awareness.",
            "camera_motion": "grid_stabilize",
            "palette": "#2f6f52",
            "dialogue_overlay": [
                {"speaker": "Enigma", "text": "You cannot stop the arrow mid-flight, Dimensional. You can only wake up while it flies."}
            ]
        }
    ],
    "field_guide": {
        "pack_id": "research-pack-01-lucid-entrainment",
        "topic": "Lucid Awareness, Trauma Loops & 432Hz Frequency Entrainment",
        "summary": "Public neuroscience and acoustic entrainment protocols for waking up inside dream states and breaking involuntary stress loops.",
        "how_to_steps": [
            "Pair two consistent daytime sensory cues with a five-second reality check to keep prefrontal awareness active in REM sleep.",
            "Use stereo headphone binaural frequency differentials (4-8 Hz theta) alongside 432Hz harmonic tuning to bridge waking and dream states.",
            "Use Wake-Back-to-Bed (WBTB) after 5-6 hours of sleep with brief note logging before returning to rest.",
            "Capture dream coordinates immediately upon waking before neurochemical memory decay."
        ],
        "public_concepts": [
            "Metacognitive State Testing",
            "Binaural Theta Entrainment",
            "432Hz Harmonic Tuning",
            "WBTB REM Cycling"
        ]
    },
    "audio_cue": {
        "track_ref": "The Other Side of the Static",
        "stem_mode": "432hz_ambient_stem",
        "bpm": 140
    },
    "citadel_hook": {
        "unlock_node": "memorial_hall_lucid_weaver",
        "faction_shift": "Dark_Resurgence"
    },
    "cross_refs": {
        "characters": [
            "dimensional_joker",
            "the_toymaker",
            "twisted_toymaker",
            "saberwolf",
            "enigma"
        ],
        "locations": ["city_of_dreams", "villa_rica_nexus"],
        "previous_chapter": 27,
        "next_chapter": 29
    }
}

def ingest_panel_video(chapter_num: int, panel_id: str) -> dict:
    """Checks assets/comic/incoming/<panel_id>.* and compiles 720p webm + last-frame png."""
    ch_dir = COMIC_ASSETS / f"ch{chapter_num:02d}"
    ch_dir.mkdir(parents=True, exist_ok=True)
    webm_out = ch_dir / f"{panel_id}.webm"
    png_out = ch_dir / f"{panel_id}_last.png"

    source_file = None
    for ext in (".mp4", ".mov", ".webm", ".mkv", ".gif"):
        candidate = INCOMING / f"{panel_id}{ext}"
        if candidate.exists():
            source_file = candidate
            break

    ffmpeg = shutil.which("ffmpeg")
    if source_file and ffmpeg:
        subprocess.run([
            ffmpeg, "-y", "-i", str(source_file),
            "-t", "3.0", "-vf", "scale=720:-2",
            "-an", "-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0",
            str(webm_out)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([
            ffmpeg, "-y", "-sseof", "-0.1", "-i", str(webm_out),
            "-vframes", "1", str(png_out)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if webm_out.exists() and png_out.exists():
        return {
            "media_mode": "video_loop",
            "media_loop": f"assets/comic/ch{chapter_num:02d}/{panel_id}.webm",
            "anchor_frame": f"assets/comic/ch{chapter_num:02d}/{panel_id}_last.png"
        }
    return {
        "media_mode": "procedural_stage",
        "media_loop": "",
        "anchor_frame": ""
    }

def main():
    PACKETS_DIR.mkdir(parents=True, exist_ok=True)
    packet = json.loads(json.dumps(CHAPTER_28_DEF))
    for panel in packet["panels"]:
        media_info = ingest_panel_video(packet["chapter"], panel["panel_id"])
        panel.update(media_info)

    out_file = PACKETS_DIR / "ch-28.json"
    out_file.write_text(json.dumps(packet, indent=2) + "\n", encoding="utf-8")

    manifest = {
        "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
        "book": "Dreams of Chaos",
        "total_chapters_compiled": 1,
        "chapters": [
            {
                "chapter": packet["chapter"],
                "part": packet["part"],
                "part_title": packet["part_title"],
                "title": packet["title"],
                "slug": packet["slug"],
                "packet_path": "books/dreams_of_chaos/packets/ch-28.json",
                "markdown_path": packet["markdown_source"]
            }
        ]
    }
    MANIFEST_OUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Compiled {out_file.relative_to(ROOT)} and {MANIFEST_OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
