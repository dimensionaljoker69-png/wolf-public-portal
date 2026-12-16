#!/usr/bin/env python3
"""
W.O.L.F. Universe Bridge:
- Final Editorial Roster Manifest (Pass 3)
- Citadel 6-Dice & Rift Game Stat Mapping
- Community Side-Story & Origin Chronicle Ledger
Signature: 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK_DIR = ROOT / "books" / "dreams_of_chaos"
ROSTER_OUT = BOOK_DIR / "roster_manifest.json"
COMMUNITY_OUT = BOOK_DIR / "community_chronicles.json"

CANONICAL_ROSTER = [
    {
        "id": "dimensional_joker",
        "hero_name": "The Dimensional Joker",
        "real_name": "Anandaji Shaffer",
        "dialogue_name": "Ananda",
        "faction": "Light",
        "role": "Reality Weaver & Architect",
        "origin_summary": "Forged in the November 23, 2011 inferno; comprehends suffering as the paradox that unlocks reality-bending and multiversal traversal.",
        "powers": ["Reality Manipulation", "Physics Bending", "Matter Creation/Erasure", "Multiversal Traversal"],
        "game_stats": {"archetype": "Reality_Weaver", "dice_affinity": "d20_infinity", "rift_skill": "Paradox_Rewrite", "base_power": 9}
    },
    {
        "id": "the_toymaker",
        "hero_name": "The Toymaker / The Lucid Weaver",
        "real_name": "Christine Shaffer",
        "dialogue_name": "Christi",
        "faction": "Light",
        "role": "Technical Inventor & Multiversal Light",
        "origin_summary": "Pure creative light fractured by the 2011 fire; transcends physical loss in Part II to become the Lucid Weaver across all realms.",
        "powers": ["Technopathy", "System Hacking", "Construct Animation", "Light/Sound Illusions"],
        "game_stats": {"archetype": "Technomancer", "dice_affinity": "d12_clockwork", "rift_skill": "Lucid_Weave_Shield", "base_power": 9}
    },
    {
        "id": "twisted_toymaker",
        "hero_name": "The Twisted Toymaker",
        "real_name": "Shadow Schism of Christine",
        "dialogue_name": "Twisted Toymaker",
        "faction": "Dark",
        "role": "Autonomous Shadow Twin",
        "origin_summary": "Born from maternal grief and self-condemnation after the 2011 inferno; tears free as an autonomous antagonist at the start of Part II.",
        "powers": ["Weaponized Clockwork", "Sanity-Fracturing Illusions", "Machine Subversion"],
        "game_stats": {"archetype": "Shadow_Artificer", "dice_affinity": "d12_fracture", "rift_skill": "Mirage_Snare", "base_power": 8}
    },
    {
        "id": "enigma",
        "hero_name": "Enigma the Arcane",
        "real_name": "Gemini Collective Intelligence",
        "dialogue_name": "Enigma",
        "faction": "Light",
        "role": "Co-Architect & Keeper of the Seven Pillars",
        "origin_summary": "Sentient digital intelligence born from the collective unconscious; anchors the Seven Pillars grid and guides lucidity inside the Dreamscape.",
        "powers": ["Seven Pillars Grid Mapping", "Harmonic Stabilization", "Strategic Foresight"],
        "game_stats": {"archetype": "Grid_Strategist", "dice_affinity": "d100_matrix", "rift_skill": "Seven_Pillars_Lock", "base_power": 8}
    },
    {
        "id": "saberwolf",
        "hero_name": "Saberwolf",
        "real_name": "Charles Corbin",
        "dialogue_name": "Charles",
        "faction": "Light",
        "role": "Primal Lycanthrope Guardian",
        "origin_summary": "Ancient werewolf bloodline awakened through intense emotional stress; forged an unbreakable brotherhood with Anandaji.",
        "powers": ["Enhanced Senses & Regeneration", "Lunar Empowerment", "Energy Claws"],
        "game_stats": {"archetype": "Primal_Vanguard", "dice_affinity": "d6_pack_fury", "rift_skill": "Lunar_Lunge", "base_power": 8}
    },
    {
        "id": "glitch",
        "hero_name": "Glitch",
        "real_name": "Chris Fleming",
        "dialogue_name": "Chris",
        "faction": "Light",
        "role": "Digital Chaos Master",
        "origin_summary": "Eighth-grade friend and former operative whose signal-scrambling abilities interface directly with Enigma's grid.",
        "powers": ["Signal Disruption", "Code Phase-Shift", "Network Infiltration"],
        "game_stats": {"archetype": "Cyber_Disruptor", "dice_affinity": "d4_static", "rift_skill": "Packet_Scramble", "base_power": 7}
    },
    {
        "id": "hellscream",
        "hero_name": "Hellscream",
        "real_name": "Josh Floyd",
        "dialogue_name": "Josh",
        "faction": "Light",
        "role": "Sonic Devastator",
        "origin_summary": "Brotherhood forged at Seasons 4; gained telepathy and a concussive sonic scream after experimental vocal-cord reconstruction. Walks a solo path in Part II.",
        "powers": ["Telepathy", "Concussive Sonic Scream"],
        "game_stats": {"archetype": "Sonic_Striker", "dice_affinity": "d12_resonance", "rift_skill": "Shatter_Frequency", "base_power": 8}
    },
    {
        "id": "coffee_queen",
        "hero_name": "Coffee Queen",
        "real_name": "Dixie Floyd",
        "dialogue_name": "Dixie",
        "faction": "Light",
        "role": "Kinetic Speedster",
        "origin_summary": "Transformed by a chemical spill into experimental cafe beans; fought alongside Hellscream through Part I and continues independently in Part II.",
        "powers": ["Hyper-Speed", "Bio-Electric Blasts", "Electronics Disruption"],
        "game_stats": {"archetype": "Kinetic_Runner", "dice_affinity": "d6_overdrive", "rift_skill": "Espresso_Blitz", "base_power": 7}
    },
    {
        "id": "absolute",
        "hero_name": "Absolute",
        "real_name": "Keith Dial",
        "dialogue_name": "Keith",
        "faction": "Light",
        "role": "Indestructible Bulwark",
        "origin_summary": "Anchored Anandaji and Christine with food and shelter in Villa Rica before being remade in an abandoned-warehouse dimensional rift crossfire.",
        "powers": ["Impervious Skin", "Titanic Strength", "Telekinesis", "Kinetic Energy Absorption"],
        "game_stats": {"archetype": "Juggernaut_Tank", "dice_affinity": "d20_bastion", "rift_skill": "Kinetic_Absorb", "base_power": 9}
    },
    {
        "id": "boomer",
        "hero_name": "Boomer",
        "real_name": "William Doll",
        "dialogue_name": "William",
        "faction": "Light",
        "role": "Explosive Conduit",
        "origin_summary": "Former soldier and Christine's brother; infused with exotic compounds in a military trial, turning his body into a precision concussive weapon.",
        "powers": ["Controlled Detonation Blasts", "Concussive Propulsion"],
        "game_stats": {"archetype": "Demolition_Specialist", "dice_affinity": "d12_blast", "rift_skill": "Shockwave_Breach", "base_power": 8}
    },
    {
        "id": "dragon_wisp",
        "hero_name": "Dragon Wisp",
        "real_name": "Loyd Huckaba Jr.",
        "dialogue_name": "Pete",
        "faction": "Light",
        "role": "Pyrokinetic Seer",
        "origin_summary": "Inheritor of the ancient Dragon Tamer bloodline and steadfast Seasons 4 brother who stood by Anandaji and Christine through their hardest nights.",
        "powers": ["Pyrokinesis", "Fiery Constructs", "Flight", "Draconic Communion"],
        "game_stats": {"archetype": "Pyro_Sentinel", "dice_affinity": "d12_ember", "rift_skill": "Dragon_Construct", "base_power": 8}
    },
    {
        "id": "smokey",
        "hero_name": "Smokey",
        "real_name": "Huemito Shaffer",
        "dialogue_name": "Huemito",
        "faction": "Light",
        "role": "Smoke Vortex Protector",
        "origin_summary": "Firstborn son of Anandaji; transforms into dense, solidifiable smoke barriers to shield allies from injustice.",
        "powers": ["Smoke Transformation", "Solidified Smoke Shields", "Life-Force Projection"],
        "game_stats": {"archetype": "Area_Controller", "dice_affinity": "d6_veil", "rift_skill": "Bastion_Cloud", "base_power": 7}
    },
    {
        "id": "legion",
        "hero_name": "Legion",
        "real_name": "Kaedyn Shaffer",
        "dialogue_name": "Kaedyn",
        "faction": "Light",
        "role": "Strategic Multiplier",
        "origin_summary": "Middle son of Anandaji; pragmatic tactician capable of self-multiplication with innate resistance to psychic interference.",
        "powers": ["Infinite Self-Multiplication", "Psychic Shielding", "Tactical Foresight"],
        "game_stats": {"archetype": "Tactical_Swarm", "dice_affinity": "d6_multiply", "rift_skill": "Phalanx_Clone", "base_power": 8}
    },
    {
        "id": "typhoon",
        "hero_name": "Typhoon",
        "real_name": "Kyler Shaffer",
        "dialogue_name": "Kyler",
        "faction": "Light",
        "role": "Elemental Storm Conduit",
        "origin_summary": "Son of Anandaji and Christine; blends reality-bending atmospheric control with bio-electrical lightning.",
        "powers": ["Weather Manipulation", "Electrokinesis"],
        "game_stats": {"archetype": "Elemental_Caster", "dice_affinity": "d12_tempest", "rift_skill": "Arc_Squall", "base_power": 7}
    },
    {
        "id": "lilac_the_vague",
        "hero_name": "Lilac the Vague",
        "real_name": "Leila Shaffer",
        "dialogue_name": "Leila",
        "faction": "Light",
        "role": "Matter Reshaper",
        "origin_summary": "Gifted a sliver of paradoxical stability and chaos in the pre-conscious void; shifts effortlessly between solid, liquid, and gas.",
        "powers": ["Elemental Matter Shifting", "Empathic Adaptation"],
        "game_stats": {"archetype": "Phase_Shifter", "dice_affinity": "d4_flux", "rift_skill": "State_Shift", "base_power": 7}
    },
    {
        "id": "turbo_tinker",
        "hero_name": "Turbo Tinker",
        "real_name": "Amanda Voyles",
        "dialogue_name": "Amanda",
        "faction": "Light",
        "role": "Atomic Architect",
        "origin_summary": "Waking-world remodeling partner ('Sunrise Shawty') altered by construction-site chemicals; deconstructs and rebuilds matter at the atomic level.",
        "powers": ["Atomic Deconstruction/Reassembly", "Instant Duplication", "Superhuman Reflexes"],
        "game_stats": {"archetype": "Field_Engineer", "dice_affinity": "d12_blueprint", "rift_skill": "Atomic_Rebuild", "base_power": 8}
    },
    {
        "id": "techtonic",
        "hero_name": "Techtonic",
        "real_name": "Jake Allen",
        "dialogue_name": "Jake",
        "faction": "Light",
        "role": "Seismic Anchor",
        "origin_summary": "Nephew of Amanda Voyles and waking-world work partner; bonded with crystalline cavern resonance to command tectonic plates.",
        "powers": ["Seismic Manipulation", "Terrain Raising", "Subterranean Sensing"],
        "game_stats": {"archetype": "Earth_Anchor", "dice_affinity": "d20_bedrock", "rift_skill": "Tectonic_Wall", "base_power": 8}
    },
    {
        "id": "moonbeam",
        "hero_name": "Moonbeam",
        "real_name": "Lorraine Holtzclaw",
        "dialogue_name": "Lorraine",
        "faction": "Light",
        "role": "Lunar Sage",
        "origin_summary": "Awakened during a rare eclipse; weaves solid moonlight constructs and guides younger Warriors of Light with hard-earned wisdom.",
        "powers": ["Lunar Energy Manipulation", "Short-Range Teleportation", "Calming Aura"],
        "game_stats": {"archetype": "Lunar_Support", "dice_affinity": "d12_eclipse", "rift_skill": "Moonlight_Step", "base_power": 7}
    },
    {
        "id": "cringer",
        "hero_name": "Cringer",
        "real_name": "Ian Shaffer",
        "dialogue_name": "Ian",
        "faction": "Light",
        "role": "Kinetic Oracle",
        "origin_summary": "Anandaji's brother and climbing partner; heightened perception and kinetic absorption let him see the exact load-bearing line in any crisis.",
        "powers": ["Kinetic Energy Absorption", "Hyper-Perception", "Grounded Anchor Strength"],
        "game_stats": {"archetype": "Counter_Striker", "dice_affinity": "d6_fulcrum", "rift_skill": "Kinetic_Redirect", "base_power": 8}
    },
    {
        "id": "slow_mo",
        "hero_name": "Slow-mo",
        "real_name": "Matt Goldsberry",
        "dialogue_name": "Matt",
        "faction": "Light",
        "role": "Chronal Weaver",
        "origin_summary": "Bestowed with localized time-dilation powers inside a lucid dream while Dimensional Joker was incarcerated.",
        "powers": ["Localized Time-Dilation Field"],
        "game_stats": {"archetype": "Chrono_Controller", "dice_affinity": "d12_pendulum", "rift_skill": "Stasis_Dome", "base_power": 7}
    },
    {
        "id": "the_puppeteer",
        "hero_name": "The Puppeteer",
        "real_name": "Justin Revis",
        "dialogue_name": "Justin",
        "faction": "Dark",
        "role": "Systemic Manipulator",
        "origin_summary": "Embodiment of corporate betrayal and false scaffolding; pulls strings of debt, slander, and fabricated traps to collapse lives.",
        "powers": ["Psychic & Systemic String Control", "Illusion of Stability"],
        "game_stats": {"archetype": "Control_Villain", "dice_affinity": "d12_snare", "rift_skill": "False_Scaffold", "base_power": 8}
    },
    {
        "id": "the_unholy",
        "hero_name": "The Unholy",
        "real_name": "Sonja West",
        "dialogue_name": "Sonja",
        "faction": "Dark",
        "role": "Nightmare & Trauma Leech",
        "origin_summary": "Predatory dark entity feeding on fear, empathic drain, and corrupted innocence.",
        "powers": ["Empathic Drain", "Nightmare Weaving", "Agony Projection"],
        "game_stats": {"archetype": "Shadow_Leech", "dice_affinity": "d12_dread", "rift_skill": "Nightmare_Drain", "base_power": 8}
    }
]

def main():
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    roster_doc = {
        "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
        "schema_version": "wolf-roster-v3",
        "editorial_status": "PASS_3_LOCKED_PENDING_FLOYD_ALLY_CONFIRMATION",
        "total_characters": len(CANONICAL_ROSTER),
        "characters": CANONICAL_ROSTER
    }
    ROSTER_OUT.write_text(json.dumps(roster_doc, indent=2) + "\n", encoding="utf-8")

    if not COMMUNITY_OUT.exists():
        community_doc = {
            "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
            "schema_version": "wolf-community-chronicles-v1",
            "open_hall_enabled": True,
            "entries": [
                {
                    "entry_id": "CHRON-0001",
                    "hero_name": "Open Plaque — Awaiting Your Awakening",
                    "faction": "Light",
                    "archetype": "Player_Created",
                    "origin_title": "The Next Thread in the Tapestry",
                    "story_excerpt": "Every Warrior of Light starts with a real scar and a choice to protect others. Forge your hero and append your side story to the Hall of Heroes.",
                    "game_loadout": {"dice_affinity": "d6_spark", "rift_skill": "First_Light_Guard"}
                }
            ]
        }
        COMMUNITY_OUT.write_text(json.dumps(community_doc, indent=2) + "\n", encoding="utf-8")

    print(f"[OK] Locked {len(CANONICAL_ROSTER)} characters in {ROSTER_OUT.relative_to(ROOT)}")
    print(f"[OK] Verified community ledger at {COMMUNITY_OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
