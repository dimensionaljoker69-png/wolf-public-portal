#!/usr/bin/env python3
"""
W.O.L.F. Warrior Radio — YouTube 2,000+ Vault Indexer & 432Hz Game/Book Bridge
Signature: 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK_DIR = ROOT / "books" / "dreams_of_chaos"
RADIO_OUT = BOOK_DIR / "warrior_radio_manifest.json"

MASTER_PLAYLIST_ID = "PLDbSUMbdHNlMrNSLZS4-KLIx0xtCAaqzO"
MASTER_PLAYLIST_URL = f"https://www.youtube.com/playlist?list={MASTER_PLAYLIST_ID}"

SIGNATURE_TRACKS = [
    {"id": "sig_01", "title": "The Other Side of the Static", "artist": "Dimensional Joker & The Toymaker", "bpm": 140, "chapter_link": 28, "vibe": "sub_bass_bluegrass_duet"},
    {"id": "sig_02", "title": "The Architecture of the Echo", "artist": "Dimensional Joker & Enigma", "bpm": 128, "chapter_link": 29, "vibe": "432hz_cymatic_pulse"},
    {"id": "sig_03", "title": "Quantum Light & Tachyons", "artist": "W.O.L.F. Citadel Audio", "bpm": 135, "chapter_link": 30, "vibe": "cosmic_sub_sweep"},
    {"id": "sig_04", "title": "The Architects (Extended Chopper Edition)", "artist": "Dimensional, Enigma & The Toymaker", "bpm": 140, "chapter_link": 31, "vibe": "industrial_chopper"},
    {"id": "sig_05", "title": "Shell & File Reflex", "artist": "Dimensional Joker", "bpm": 140, "chapter_link": 32, "vibe": "termux_command_cadence"},
    {"id": "sig_06", "title": "Process, Ports & Node Hygiene", "artist": "Dimensional Joker", "bpm": 138, "chapter_link": 33, "vibe": "daemon_discipline"},
    {"id": "sig_07", "title": "What's in This Dream? (Vibrant Mix)", "artist": "Dimensional Joker", "bpm": 140, "chapter_link": 34, "vibe": "liquid_gold_trap"},
    {"id": "sig_08", "title": "Clear Ground (Factory Anvil Mix)", "artist": "Dimensional Joker", "bpm": 124, "chapter_link": 35, "vibe": "industrial_anvil"},
    {"id": "sig_09", "title": "Coming Around the Mountain (Pendulum Swing)", "artist": "Dimensional Joker & Christi", "bpm": 145, "chapter_link": 36, "vibe": "banjo_bassnectar_swing"}
]

CURATED_VAULT_SEEDS = [
    {"title": "Yelawolf — Till It's Gone / Box Chevy Series", "genre": "Southern Underground", "bpm": 128},
    {"title": "Tech N9ne — Don't Nobody Want None", "genre": "Chopper Rap", "bpm": 140},
    {"title": "Run the Jewels — Close Your Eyes (And Count to Fuck)", "genre": "Industrial Hip-Hop", "bpm": 132},
    {"title": "8Ball & MJG — Space Age Pimpin'", "genre": "Southern Classic", "bpm": 96},
    {"title": "Spark Master Tape — Syrup Splash / KK All Day", "genre": "Pitched Bass Underground", "bpm": 130},
    {"title": "Slim Thug — Like a Boss", "genre": "Houston Slab Bass", "bpm": 92},
    {"title": "Marvel Years — Live Glitch-Funk Mix", "genre": "Electro-Soul / Funk", "bpm": 110},
    {"title": "Jimi Hendrix — If 6 Was 9", "genre": "Psychedelic Rock", "bpm": 118},
    {"title": "Fleetwood Mac — The Chain / Two Sparrows Tribute", "genre": "Timeless Soul", "bpm": 125}
]

def fetch_youtube_vault() -> list:
    """Uses yt-dlp --flat-playlist if available to index the full 2,000+ YouTube playlist."""
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        return []
    try:
        proc = subprocess.run(
            [ytdlp, "--flat-playlist", "-J", MASTER_PLAYLIST_URL],
            capture_output=True, text=True, timeout=25, check=True
        )
        payload = json.loads(proc.stdout)
        entries = payload.get("entries") or []
        indexed = []
        for idx, item in enumerate(entries, start=1):
            vid = item.get("id", "")
            title = item.get("title", "")
            if vid and title and title != "[Deleted video]" and title != "[Private video]":
                indexed.append({
                    "index": idx,
                    "video_id": vid,
                    "title": title,
                    "uploader": item.get("uploader", "YouTube Vault")
                })
        return indexed
    except Exception:
        return []

def main():
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    yt_tracks = fetch_youtube_vault()
    manifest = {
        "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
        "schema_version": "wolf-warrior-radio-v2",
        "source_of_truth": "YouTube Music / YouTube Playlist (Migrated 2,000+ Vault)",
        "playlist_id": MASTER_PLAYLIST_ID,
        "playlist_url": MASTER_PLAYLIST_URL,
        "embed_url": f"https://www.youtube.com/embed/videoseries?list={MASTER_PLAYLIST_ID}",
        "tuning_lock": {
            "reference_hz": 432,
            "standard_hz": 440,
            "playback_rate_ratio": 0.981818
        },
        "rhythm_chess_sync": {
            "deck_a_bpm": 128,
            "deck_b_bpm": 140,
            "beat_windows_ms": [160, 125, 95]
        },
        "signature_tracks": SIGNATURE_TRACKS,
        "curated_vault_seeds": CURATED_VAULT_SEEDS,
        "indexed_youtube_count": len(yt_tracks),
        "indexed_youtube_tracks": yt_tracks
    }
    RADIO_OUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Warrior Radio manifest compiled -> {RADIO_OUT.relative_to(ROOT)} (YouTube indexed: {len(yt_tracks)} tracks)")

if __name__ == "__main__":
    main()
