#!/usr/bin/env python3
"""
W.O.L.F. Dreams of Chaos — Part II: Lucid Dreams (Chapters 29–36 Batch Compiler)
Signature: 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INCOMING = ROOT / "assets" / "comic" / "incoming"
COMIC_ASSETS = ROOT / "assets" / "comic"
CHAPTERS_DIR = ROOT / "books" / "dreams_of_chaos" / "chapters"
PACKETS_DIR = ROOT / "books" / "dreams_of_chaos" / "packets"
MANIFEST_OUT = ROOT / "books" / "dreams_of_chaos" / "chapters_manifest.json"

CHAPTERS_29_36 = [
    {
        "chapter": 29,
        "slug": "ch-29-architecture-of-the-echo",
        "title": "Chapter 29: The Architecture of the Echo",
        "timeline_anchor": "Lucid Layer I // The Seven Pillars",
        "audio_cue": {"track_ref": "The Architecture of the Echo", "stem_mode": "432hz_cymatic_stem", "bpm": 128},
        "citadel_hook": {"unlock_node": "seven_pillars_resonance", "faction_shift": "Harmonic_Stabilization"},
        "cross_refs": {
            "characters": ["dimensional_joker", "enigma", "legion", "techtonic", "glitch"],
            "locations": ["dreamscape_grid", "city_of_dreams"],
            "previous_chapter": 28,
            "next_chapter": 30
        },
        "panels": [
            {
                "panel_id": "ch29_p01",
                "title": "The Silence Between the Notes",
                "beat": "Enigma unfolds the Seven Pillars geometry across the fractured Dreamscape while Legion, Techtonic, and Glitch hold the waking perimeter.",
                "camera_motion": "grid_expand",
                "palette": "#479c74",
                "dialogue": [
                    {"speaker": "Enigma", "text": "Matter is not a wall, Dimensional. It is a chord held in tension—and any chord can be retuned."}
                ]
            },
            {
                "panel_id": "ch29_p02",
                "title": "Cymatic Standing Waves",
                "beat": "Dimensional Joker strikes the shattered ground; sand and starlight organize into geometric cymatic rings at a 3:2 Perfect Fifth ratio.",
                "camera_motion": "harmonic_pulse",
                "palette": "#b59038",
                "dialogue": [
                    {"speaker": "Dimensional Joker", "text": "If the cage is built out of low-frequency noise, we change the frequency."}
                ]
            },
            {
                "panel_id": "ch29_p03",
                "title": "The Two-Fold Key",
                "beat": "The Joker's Paradox locks into the Dreamscape: Nothing is True (fixed suffering is an illusion); Everything is Permitted (you are the architect of your response).",
                "camera_motion": "slow_push_in",
                "palette": "#4a6f8a",
                "dialogue": [
                    {"speaker": "Narrator", "text": "The bars of the cell were made of sound, and sound obeys the hand that tunes the wire."}
                ]
            }
        ],
        "field_guide": {
            "pack_id": "research-pack-02-vibratory-physics",
            "topic": "Sympathetic Vibratory Physics, Cymatics & Perfect Fifth (3:2) Acoustics",
            "summary": "How standing waves, harmonic ratios, and acoustic resonance organize physical matter and nervous-system states.",
            "how_to_steps": [
                "Observe cymatic nodal patterns: when a plate or fluid vibrates at a resonant frequency, particles collect along zero-displacement nodes.",
                "Apply the Perfect Fifth (3:2 frequency ratio) in audio design to create stable, low-dissonance harmonic anchors.",
                "Use sympathetic resonance deliberately: external rhythmic stability entrains erratic internal breathing and heart-rate variability."
            ],
            "public_concepts": ["Cymatics", "Standing Wave Nodes", "3:2 Perfect Fifth Ratio", "Sympathetic Resonance"]
        }
    },
    {
        "chapter": 30,
        "slug": "ch-30-shadows-slow-light-and-tachyons",
        "title": "Chapter 30: Shadows, Slow Light & Tachyons",
        "timeline_anchor": "Lucid Layer II // Observer Horizon",
        "audio_cue": {"track_ref": "Quantum Light & Tachyons", "stem_mode": "sub_bass_sweep_stem", "bpm": 135},
        "citadel_hook": {"unlock_node": "sky_sentinel_observatory", "faction_shift": "Temporal_Parallax"},
        "cross_refs": {
            "characters": ["dimensional_joker", "enigma", "slow_mo", "moonbeam"],
            "locations": ["observer_horizon", "sky_sentinel_dome"],
            "previous_chapter": 29,
            "next_chapter": 31
        },
        "panels": [
            {
                "panel_id": "ch30_p01",
                "title": "The Shadow Sweep",
                "beat": "Darkness sweeps across the horizon faster than light—not because mass breaks the barrier, but because a shadow carries no matter.",
                "camera_motion": "pan_horizon",
                "palette": "#4a6f8a",
                "dialogue": [
                    {"speaker": "Enigma", "text": "Fear moves like a shadow across a wall: faster than the beam, yet completely hollow."}
                ]
            },
            {
                "panel_id": "ch30_p02",
                "title": "Slow Light & The Andromeda Split",
                "beat": "Slow-mo bends local time around the observatory dome as two observers walking past each other experience conflicting moments of the same distant event.",
                "camera_motion": "time_dilate",
                "palette": "#b59038",
                "dialogue": [
                    {"speaker": "Dimensional Joker", "text": "Two steps apart on the same sidewalk, and the sky shows two different wars."}
                ]
            },
            {
                "panel_id": "ch30_p03",
                "title": "Scanning the Transient Sky",
                "beat": "Dimensional Joker aligns the celestial dome to separate real astronomical transients from optical ghosts.",
                "camera_motion": "dome_rotate",
                "palette": "#2f6f52",
                "dialogue": [
                    {"speaker": "Moonbeam", "text": "Look past the glare. The real signal always leaves coordinates."}
                ]
            }
        ],
        "field_guide": {
            "pack_id": "research-pack-03-physics-astronomy",
            "topic": "Shadow-Sweep Velocity, Slow Light, Andromeda Paradox & Transient Astronomy",
            "summary": "Relativistic perspective effects, refractive light slowing, and citizen-science astronomical anomaly verification.",
            "how_to_steps": [
                "Distinguish phase/shadow velocity from information transfer: a projected shadow can sweep faster than c without violating relativity.",
                "Understand slow light: high-dispersion media and Bose-Einstein condensates reduce group velocity without altering vacuum c.",
                "Apply the Andromeda Paradox: observers in relative motion slice simultaneity planes differently across cosmic distances.",
                "Verify astronomical transients using multi-epoch sky surveys (e.g., ZTF alert streams) to rule out sensor artifacts or satellites."
            ],
            "public_concepts": ["Relativity of Simultaneity", "Slow-Light Dispersion", "Shadow-Sweep Kinematics", "Transient Survey Verification"]
        }
    },
    {
        "chapter": 31,
        "slug": "ch-31-spiral-and-unbreakable-sequence",
        "title": "Chapter 31: The Spiral & The Unbreakable Sequence",
        "timeline_anchor": "Lucid Layer III // Fibonacci Gate",
        "audio_cue": {"track_ref": "The Pi-Equation", "stem_mode": "chopper_grid_stem", "bpm": 145},
        "citadel_hook": {"unlock_node": "fibonacci_gate_ledger", "faction_shift": "Hash_Verified"},
        "cross_refs": {
            "characters": ["dimensional_joker", "enigma", "turbo_tinker"],
            "locations": ["spiral_vault", "dreamscape_grid"],
            "previous_chapter": 30,
            "next_chapter": 32
        },
        "panels": [
            {
                "panel_id": "ch31_p01",
                "title": "The Infinite Stream of Pi",
                "beat": "Inside the Spiral Vault, Turbo Tinker and Enigma trace an endless non-repeating sequence of digits encoding every possible state.",
                "camera_motion": "spiral_zoom",
                "palette": "#b59038",
                "dialogue": [
                    {"speaker": "Turbo Tinker", "text": "No pattern repeats, yet every structure in the build is hiding inside the digits."}
                ]
            },
            {
                "panel_id": "ch31_p02",
                "title": "Thirteen Gates of Verification",
                "beat": "Dimensional Joker seals the timeline behind thirteen sequential Fibonacci locks—each step verifying the integrity of every step before it.",
                "camera_motion": "gate_lock",
                "palette": "#2f6f52",
                "dialogue": [
                    {"speaker": "Dimensional Joker", "text": "If a single byte drifts or a single lie sneaks in, the whole chain halts before it ships."}
                ]
            },
            {
                "panel_id": "ch31_p03",
                "title": "The Permanent Receipt",
                "beat": "A cryptographic fingerprint stamps the ledger—proving the truth survived the fire intact.",
                "camera_motion": "stamp_flash",
                "palette": "#479c74",
                "dialogue": [
                    {"speaker": "Enigma", "text": "One-way math. You cannot forge the past once the receipt is chained."}
                ]
            }
        ],
        "field_guide": {
            "pack_id": "research-pack-04-math-cryptography",
            "topic": "Pi Normality, Bailey-Crandall Hypothesis, Fibonacci Gates & SHA-256 Chains",
            "summary": "Deterministic math, sequential state-machine validation, and tamper-evident cryptographic hash chains.",
            "how_to_steps": [
                "Explore Pi normality & the Bailey-Crandall hypothesis: investigating whether irrational constants distribute every finite digit sequence uniformly.",
                "Use Fibonacci progression (1, 1, 2, 3, 5, 8, 13) to stage validation checks from fast syntax scans up to full-tree back-checks.",
                "Chain SHA-256 digests into append-only JSONL logs so any unauthorized modification immediately breaks downstream verification."
            ],
            "public_concepts": ["Pi Normality", "Bailey-Crandall Hypothesis", "Fibonacci State Gates", "SHA-256 Append-Only Ledgers"]
        }
    },
    {
        "chapter": 32,
        "slug": "ch-32-sovereign-nodes-in-closed-matrix",
        "title": "Chapter 32: Sovereign Nodes in a Closed Matrix",
        "timeline_anchor": "Lucid Layer IV // Edge Autonomy",
        "audio_cue": {"track_ref": "Shell & File Reflex", "stem_mode": "industrial_808_stem", "bpm": 140},
        "citadel_hook": {"unlock_node": "sovereign_mesh_relay", "faction_shift": "Off_Grid_Resilience"},
        "cross_refs": {
            "characters": ["dimensional_joker", "glitch", "enigma"],
            "locations": ["pocket_citadel", "west_georgia_corridor"],
            "previous_chapter": 31,
            "next_chapter": 33
        },
        "panels": [
            {
                "panel_id": "ch32_p01",
                "title": "When the Central Towers Go Dark",
                "beat": "The Puppeteer's corporate grid severs external cloud links, expecting the Warriors of Light to go blind.",
                "camera_motion": "blackout_flicker",
                "palette": "#8c1d24",
                "dialogue": [
                    {"speaker": "Glitch", "text": "They cut the main trunk line—thinking we needed their servers to think."}
                ]
            },
            {
                "panel_id": "ch32_p02",
                "title": "Intelligence in the Palm of Your Hand",
                "beat": "Dimensional Joker boots sovereign edge nodes from pocket hardware—running local inference and delay-tolerant mesh routing with zero corporate leash.",
                "camera_motion": "node_ignite",
                "palette": "#479c74",
                "dialogue": [
                    {"speaker": "Dimensional Joker", "text": "No desktop tower. No rented throne. Everything we need fits in a backpack and runs on batteries."}
                ]
            },
            {
                "panel_id": "ch32_p03",
                "title": "Post-Quantum Armor",
                "beat": "Enigma wraps every peer-to-peer handshake in hybrid post-quantum encryption so future machines cannot retroactively crack today's truth.",
                "camera_motion": "shield_lock",
                "palette": "#4a6f8a",
                "dialogue": [
                    {"speaker": "Enigma", "text": "Encrypt for tomorrow's adversary, not yesterday's."}
                ]
            }
        ],
        "field_guide": {
            "pack_id": "research-pack-05-sovereign-edge-pqc",
            "topic": "Sovereign Mobile Edge Compute, Mesh Networking & Post-Quantum Cryptography",
            "summary": "Running local AI, delay-tolerant packet meshes, and quantum-resistant encryption on low-power ARM hardware.",
            "how_to_steps": [
                "Run quantized GGUF language models locally on ARM64 Linux/Termux environments via llama.cpp for offline reasoning.",
                "Build resilient peer-to-peer topologies with Reticulum (RNS) over LoRa, packet radio, Wi-Fi, or local interfaces without central authorities.",
                "Adopt hybrid post-quantum key exchange (X25519MLKEM768) and age/sops encrypted secret stores to protect data at rest and in transit."
            ],
            "public_concepts": ["ARM64 Local Inference (llama.cpp)", "Reticulum Mesh Stack", "X25519MLKEM768 Hybrid PQC", "Age Secrets Encryption"]
        }
    },
    {
        "chapter": 33,
        "slug": "ch-33-the-cephalopod-grid",
        "title": "Chapter 33: The Cephalopod Grid",
        "timeline_anchor": "Lucid Layer V // Distributed Reflex",
        "audio_cue": {"track_ref": "Process, Ports & Node Hygiene", "stem_mode": "percussive_pulse_stem", "bpm": 138},
        "citadel_hook": {"unlock_node": "decentralized_arm_reflex", "faction_shift": "Fault_Tolerant_Sync"},
        "cross_refs": {
            "characters": ["dimensional_joker", "legion", "cringer", "enigma"],
            "locations": ["abyssal_trench", "dreamscape_grid"],
            "previous_chapter": 32,
            "next_chapter": 34
        },
        "panels": [
            {
                "panel_id": "ch33_p01",
                "title": "Nine Brains, Zero Bottlenecks",
                "beat": "Deep in the Dreamscape ocean, Enigma reveals the octopus blueprint: two-thirds of its neurons live directly in its arms, reacting independently without waiting for central permission.",
                "camera_motion": "fluid_drift",
                "palette": "#4a6f8a",
                "dialogue": [
                    {"speaker": "Enigma", "text": "A centralized brain is a single point of failure. Give every limb local reflex and the organism cannot be paralyzed."}
                ]
            },
            {
                "panel_id": "ch33_p02",
                "title": "Autonomous Squads",
                "beat": "Legion and Cringer coordinate detached units across separate sectors—each node logging local truth even while disconnected.",
                "camera_motion": "split_pan",
                "palette": "#2f6f52",
                "dialogue": [
                    {"speaker": "Legion", "text": "Every unit holds its own ledger until the bridge reconnects."}
                ]
            },
            {
                "panel_id": "ch33_p03",
                "title": "Causal Reconciliation",
                "beat": "When the disconnected nodes reunite, Hybrid Logical Clocks merge their histories cleanly without overwriting a single event.",
                "camera_motion": "merge_wave",
                "palette": "#b59038",
                "dialogue": [
                    {"speaker": "Dimensional Joker", "text": "No lost frames. Every timeline stitches back in exact causal order."}
                ]
            }
        ],
        "field_guide": {
            "pack_id": "research-pack-06-biomimetic-sync",
            "topic": "Biomimetic Distributed Systems, SQLite WAL & Hybrid Logical Clocks",
            "summary": "Designing edge-autonomous software modeled on cephalopod neurobiology with deterministic offline-first synchronization.",
            "how_to_steps": [
                "Decouple local execution from central servers so edge nodes continue operating autonomously during network partitions.",
                "Configure SQLite in Write-Ahead Logging (WAL) mode for concurrent non-blocking local reads and atomic writes.",
                "Order distributed events across offline nodes using Hybrid Logical Clocks (HLC) combining physical wall time with monotonic counters."
            ],
            "public_concepts": ["Cephalopod Distributed Control", "SQLite WAL Concurrency", "Hybrid Logical Clocks (HLC)", "Offline-First Sync"]
        }
    },
    {
        "chapter": 34,
        "slug": "ch-34-eyes-in-the-static",
        "title": "Chapter 34: Eyes in the Static",
        "timeline_anchor": "Lucid Layer VI // Perimeter Awareness",
        "audio_cue": {"track_ref": "The Other Side of the Static", "stem_mode": "radar_ping_stem", "bpm": 132},
        "citadel_hook": {"unlock_node": "csi_spatial_sentinel", "faction_shift": "Perimeter_Lock"},
        "cross_refs": {
            "characters": ["dimensional_joker", "absolute", "dragon_wisp", "enigma"],
            "locations": ["abandoned_warehouse", "rydal_perimeter"],
            "previous_chapter": 33,
            "next_chapter": 35
        },
        "panels": [
            {
                "panel_id": "ch34_p01",
                "title": "Reading the Ripples in Invisible Waves",
                "beat": "Inside a pitch-black warehouse, Absolute and Dragon Wisp sense shadow figures moving behind concrete walls by reading subtle distortions in ambient radio waves.",
                "camera_motion": "wave_scan",
                "palette": "#479c74",
                "dialogue": [
                    {"speaker": "Absolute", "text": "No cameras. No spotlights. Every step they take bends the invisible field."}
                ]
            },
            {
                "panel_id": "ch34_p02",
                "title": "Filtering Noise from Signal",
                "beat": "Enigma applies a Kalman filter across raw multipath reflections, stripping out static until clean movement vectors emerge.",
                "camera_motion": "focus_lock",
                "palette": "#4a6f8a",
                "dialogue": [
                    {"speaker": "Enigma", "text": "Predict the state, measure the disturbance, update the truth."}
                ]
            },
            {
                "panel_id": "ch34_p03",
                "title": "Autonomous Aerial Scouts",
                "beat": "Open-source telemetry links guide compact aerial scouts over the perimeter using standard MAVLink flight controllers.",
                "camera_motion": "ascend_track",
                "palette": "#b59038",
                "dialogue": [
                    {"speaker": "Dimensional Joker", "text": "Open firmware, open telemetry—nobody owns the sky when the community builds the wings."}
                ]
            }
        ],
        "field_guide": {
            "pack_id": "research-pack-07-csi-robotics",
            "topic": "Wi-Fi Channel State Information (CSI), Kalman Filtering & Open-Source Flight Stacks",
            "summary": "RF spatial presence detection with microcontrollers and open-source autonomous robotics telemetry.",
            "how_to_steps": [
                "Extract OFDM subcarrier amplitude and phase shifts via ESP32-S3 Wi-Fi CSI to detect motion without optical cameras.",
                "Apply a 1D/2D Kalman filter to smooth noisy RF variance into reliable presence and velocity estimates.",
                "Explore open-source flight control architectures (PX4 and ArduPilot) communicating over lightweight MAVLink binary telemetry."
            ],
            "public_concepts": ["Wi-Fi CSI Subcarrier Analysis", "Kalman State Estimation", "ESP32-S3 Edge Sensing", "MAVLink / PX4 / ArduPilot"]
        }
    },
    {
        "chapter": 35,
        "slug": "ch-35-vectors-of-weight-and-survival",
        "title": "Chapter 35: Vectors of Weight & Survival",
        "timeline_anchor": "Lucid Layer VII // Ground Truth",
        "audio_cue": {"track_ref": "Clear Ground", "stem_mode": "anvil_industrial_stem", "bpm": 124},
        "citadel_hook": {"unlock_node": "offline_survival_ark", "faction_shift": "Physical_Readiness"},
        "cross_refs": {
            "characters": ["dimensional_joker", "cringer", "boomer", "techtonic"],
            "locations": ["north_georgia_canopy", "sanctuary_ark"],
            "previous_chapter": 34,
            "next_chapter": 36
        },
        "panels": [
            {
                "panel_id": "ch35_p01",
                "title": "High in the Canopy",
                "beat": "Sixty feet up in a storm-damaged oak, Dimensional Joker and Cringer set multi-anchor rigging lines where a wrong angle doubles the load on the spar.",
                "camera_motion": "vertical_climb",
                "palette": "#2f6f52",
                "dialogue": [
                    {"speaker": "Cringer", "text": "Wide angles kill anchors. Keep the vector tight and let the math carry the weight."}
                ]
            },
            {
                "panel_id": "ch35_p02",
                "title": "The Offline Ark",
                "beat": "Boomer and Techtonic secure an offline library of medical, mechanical, and agricultural knowledge inside a ruggedized sanctuary drive.",
                "camera_motion": "vault_close",
                "palette": "#b59038",
                "dialogue": [
                    {"speaker": "Boomer", "text": "If the internet vanishes tomorrow, every blueprint to rebuild civilization stays right here in local storage."}
                ]
            },
            {
                "panel_id": "ch35_p03",
                "title": "No Broken Tools",
                "beat": "Dimensional Joker tests the line, locks his carabiner, and steps forward into the final threshold.",
                "camera_motion": "steady_hold",
                "palette": "#479c74",
                "dialogue": [
                    {"speaker": "Dimensional Joker", "text": "There is no such thing as a broken tool—only the wrong job."}
                ]
            }
        ],
        "field_guide": {
            "pack_id": "research-pack-08-rigging-offline-ark",
            "topic": "Multi-Anchor Rigging Vector Math & Offline Kiwix Knowledge Archives",
            "summary": "Physical force-multiplier geometry in high-angle rigging and offline survival knowledge preservation.",
            "how_to_steps": [
                "Calculate bridle anchor tension using T = W / (2 * cos(theta/2)): at a 120-degree internal angle, each leg carries 100% of the load; above 120 degrees, tension exceeds the load itself.",
                "Maintain redundant, load-sharing anchor points and inspect dynamic/static line bend ratios before shock loading.",
                "Download compressed offline ZIM archives (Wikipedia, medical guides, repair manuals) readable via Kiwix with zero internet connectivity."
            ],
            "public_concepts": ["Anchor Vector Force Multipliers", "Critical 120-Degree Bridle Rule", "Kiwix .ZIM Offline Archives", "Grid-Down Knowledge Preservation"]
        }
    },
    {
        "chapter": 36,
        "slug": "ch-36-the-lucid-weaver",
        "title": "Chapter 36: The Lucid Weaver (Living Epilogue)",
        "timeline_anchor": "The New Earth // Open Horizon",
        "audio_cue": {"track_ref": "Coming Around the Mountain", "stem_mode": "bluegrass_sub_finale", "bpm": 145},
        "citadel_hook": {"unlock_node": "hall_of_heroes_open_ledger", "faction_shift": "New_Earth_Active"},
        "cross_refs": {
            "characters": ["dimensional_joker", "the_toymaker", "enigma", "saberwolf", "coffee_queen", "hellscream"],
            "locations": ["hall_of_heroes", "city_of_dreams", "open_road"],
            "previous_chapter": 35,
            "next_chapter": 36
        },
        "panels": [
            {
                "panel_id": "ch36_p01",
                "title": "Across the Threshold",
                "beat": "Having carried the grief without letting it turn to hatred, Dimensional Joker sees Christine's light woven into the very architecture of the Dreamscape—not as a ghost trapped in the past, but as the Lucid Weaver guiding every traveler.",
                "camera_motion": "starlight_rise",
                "palette": "#b59038",
                "dialogue": [
                    {"speaker": "The Lucid Weaver", "text": "You didn't lose the song, Ananda. You built a world loud enough for everyone to hear it."}
                ]
            },
            {
                "panel_id": "ch36_p02",
                "title": "The Open Hall of Heroes",
                "beat": "Inside the Hall of Heroes, every Warrior of Light stands beside blank golden plaques—open invitations for the next generation to step up, claim their own powers, and write their own chapters.",
                "camera_motion": "hall_sweep",
                "palette": "#479c74",
                "dialogue": [
                    {"speaker": "Enigma", "text": "The ledger is open. Every soul who answers the call adds a new thread to the tapestry."}
                ]
            },
            {
                "panel_id": "ch36_p03",
                "title": "The Road Ahead",
                "beat": "Dimensional Joker steps out onto the open road with a truck, a camper, and a portable sovereign node—turning lived survival into free tools for every town along the way.",
                "camera_motion": "horizon_fade",
                "palette": "#2f6f52",
                "dialogue": [
                    {"speaker": "Dimensional Joker", "text": "Save all life. Treat others how you want to be treated. The story isn't over—we're just getting started."}
                ]
            }
        ],
        "field_guide": {
            "pack_id": "research-pack-09-open-community-blueprint",
            "topic": "Open-Source Community Replication & Public Resource Architecture",
            "summary": "Turning personal survival, open code, and local mutual aid into free, replicable infrastructure for any community.",
            "how_to_steps": [
                "Keep core safety directories, offline survival archives, and educational tools static, lightweight, and free of paywalls.",
                "Separate static public manifests from private operational endpoints so anyone can fork and host community mirrors safely.",
                "Document real lessons openly: shared survival knowledge turns individual hardship into collective armor."
            ],
            "public_concepts": ["Static-First Public Portals", "Zero-Paywall Community Tools", "Open Mutual-Aid Directories", "Living Documentation"]
        }
    }
]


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


def write_chapter_markdown(ch_def: dict) -> Path:
    num = ch_def["chapter"]
    md_path = CHAPTERS_DIR / f"ch-{num:02d}.md"
    lines = [
        f"# {ch_def['title']}",
        "**Part II: Lucid Dreams — Narrative & Applied Research Manual**",
        "*Signature: 🌀🧬🙃☯️🫠🧬🌀#I8A🍎*",
        "",
        "---",
        "",
        "## Part I — The Lucid Narrative",
        ""
    ]
    for idx, p in enumerate(ch_def["panels"], start=1):
        lines.append(f"### Panel {idx} | {p['title']}")
        lines.append(p["beat"])
        lines.append("")
        for d in p["dialogue"]:
            lines.append(f"> **{d['speaker']}:** \"{d['text']}\"")
        lines.append("")

    fg = ch_def["field_guide"]
    lines.extend([
        "---",
        "",
        f"## Part II — The Architect’s Field Guide: {fg['topic']}",
        "",
        fg["summary"],
        ""
    ])
    for step_idx, step in enumerate(fg["how_to_steps"], start=1):
        lines.append(f"{step_idx}. {step}")
    lines.append("")

    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path


def main():
    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
    PACKETS_DIR.mkdir(parents=True, exist_ok=True)

    manifest_entries = []

    # Preserve existing Chapter 28 packet if already compiled
    ch28_pkt_path = PACKETS_DIR / "ch-28.json"
    if ch28_pkt_path.exists():
        ch28 = json.loads(ch28_pkt_path.read_text(encoding="utf-8"))
        manifest_entries.append({
            "chapter": ch28["chapter"],
            "part": ch28["part"],
            "part_title": ch28["part_title"],
            "title": ch28["title"],
            "slug": ch28["slug"],
            "packet_path": "books/dreams_of_chaos/packets/ch-28.json",
            "markdown_path": ch28["markdown_source"]
        })

    for ch_def in CHAPTERS_29_36:
        num = ch_def["chapter"]
        md_path = write_chapter_markdown(ch_def)
        packet = {
            "schema_version": "doc-comic-v2",
            "book": "Dreams of Chaos",
            "part": 2,
            "part_title": "Lucid Dreams",
            "chapter": num,
            "slug": ch_def["slug"],
            "title": ch_def["title"],
            "timeline_anchor": ch_def["timeline_anchor"],
            "markdown_source": f"books/dreams_of_chaos/chapters/ch-{num:02d}.md",
            "panels": [],
            "field_guide": ch_def["field_guide"],
            "audio_cue": ch_def["audio_cue"],
            "citadel_hook": ch_def["citadel_hook"],
            "cross_refs": ch_def["cross_refs"]
        }
        for p in ch_def["panels"]:
            panel_obj = {
                "panel_id": p["panel_id"],
                "title": p["title"],
                "beat": p["beat"],
                "camera_motion": p["camera_motion"],
                "palette": p["palette"],
                "dialogue_overlay": p["dialogue"]
            }
            panel_obj.update(ingest_panel_video(num, p["panel_id"]))
            packet["panels"].append(panel_obj)

        pkt_file = PACKETS_DIR / f"ch-{num:02d}.json"
        pkt_file.write_text(json.dumps(packet, indent=2) + "\n", encoding="utf-8")

        manifest_entries.append({
            "chapter": num,
            "part": 2,
            "part_title": "Lucid Dreams",
            "title": ch_def["title"],
            "slug": ch_def["slug"],
            "packet_path": f"books/dreams_of_chaos/packets/ch-{num:02d}.json",
            "markdown_path": f"books/dreams_of_chaos/chapters/ch-{num:02d}.md"
        })

    manifest_entries.sort(key=lambda x: x["chapter"])
    manifest = {
        "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
        "book": "Dreams of Chaos",
        "total_chapters_compiled": len(manifest_entries),
        "chapters": manifest_entries
    }
    MANIFEST_OUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Compiled {len(manifest_entries)} chapters (Ch. 28–36) into {MANIFEST_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
