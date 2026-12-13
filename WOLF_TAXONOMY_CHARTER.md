# W.O.L.F. Taxonomy & Naming Charter (`v1.0.0`)

**Canonical Source of Truth:** `WOLF_TAXONOMY_CHARTER.json`  
**Repository:** `~/git_prod/Zeus`  
**Active Branch Policy:** Develop exclusively on `testing-ground`; never commit directly to `main` or `master`.

---

## Why This Charter Exists

Names inside W.O.L.F. are **operational coordinates**, not decorative labels. When vocabularies cross boundaries—such as Greek mythology (`ARES`) or typos (`aeries`) bleeding into Zodiac Gate 1 (`Z01-FIRE-ARIES`)—scripts lose deterministic routing, grep misses targets, and neither human operators nor local AI agents (`Cerberus` on `8097`, `Aries` on `8098`) can infer *why* a component exists from its name.

Every artifact belongs to **one** of six strict layers and carries its own reason for existing inside its header and runtime payload.

---

## 1. The Six Naming Layers

| Layer ID | Vocabulary | What It Labels | Canonical Pattern | Why This Layer Exists |
| :--- | :--- | :--- | :--- | :--- |
| **`L1-SOVEREIGN-ROOT`** | `W.O.L.F.` / `wolf_` / `wolf-` | Global namespace prefix across scripts, CLIs, daemons, and payloads | `wolf_<name>.<ext>`, `wolf-<cmd>` | Separates sovereign W.O.L.F. tooling cleanly from Android/Termux system binaries. |
| **`L2-CORE-ENGINE`** | Greek Pantheon | Master repos & persistent AI/orchestration engines (`Zeus`, `Cerberus`) | `WOLF-ENG-<ENGINE>-<ROLE>` | Assigns clear functional archetypes to long-lived autonomous systems. **`ARES` is permanently retired** to eliminate collision with `Z01-FIRE-ARIES`. |
| **`L3-ZODIAC-GATE`** | Zodiac × Fibonacci (`Z01`–`Z12`) | Ordered verification gates, audits, oracle runners, and filing slots | `z<01-12>_<elem>_<sign>_<role>.<ext>` | Zero-padded `Z01`–`Z12` forces deterministic sort order across `ls`, Git, and CI; the element encodes the exact check class. |
| **`L4-SECURITY-SPACE`** | Fortress / Spatial | Trust zones, sandboxes, staging warehouses, and cloud DBs (`Citadel`, `Airlock`, `Vault`, `Deep-Cave`, `Cabinet`, `Cortex`) | `~/wolf_<space>/`, `<scope>_archive_<UTC>` | Maps abstract security boundaries onto physical spaces so public files and private vaults never mix. |
| **`L5-HARDWARE-ROUTING`** | Strict NATO Phonetic + Hardware IDs | Cluster devices, staging bays, ESP32-S3 CSI sensors, and PQC key presets | `WOLF-NODE-<CALL>-<MODEL>`, `WOLF-CSI-S3-01`, `wolf_pqc_<scope>_<algo>_<date>` | Decouples logical roles from volatile IPs and hardware swaps. Standardizes bays strictly to NATO (`Alpha, Bravo, Charlie, Delta, Echo`). |
| **`L6-COMMERCIAL-IP`** | Public Brands & Creative IP | External portals, businesses, apps, and works (`Steel Daddies`, `Dark Jester Studios`, `Dreams of Chaos`) | `/<slug>`, `apps/<brand>/` | Keeps public branding cleanly isolated from internal infrastructure names and ports. |

---

## 2. Elemental Cycle (Why Each Gate Carries Its Element)

The four elements repeat three times as validation scales from local syntax up to multi-node and cryptographic permanence:

* **FIRE (`Z01`, `Z05`, `Z09`):** Ignition, active execution, drift triggers, and live mesh reachability.
* **EARTH (`Z02`, `Z06`, `Z10`):** Grounding, zero-placeholder hygiene, taxonomy audits, and Git branch law.
* **AIR (`Z03`, `Z07`, `Z11`):** Logic paths, unit tests, local AI oracle reasoning, and public edge routing.
* **WATER (`Z04`, `Z08`, `Z12`):** Continuity, link flow, vault/PQC secret containment, and immutable SHA-256 sealing.

---

## 3. The 12 Zodiac × Fibonacci Check Gates (`L3-ZODIAC-GATE`)

| Gate | Fib | Canonical ID | Element | Item Type / Check Scope | Service ID | Tmux Session |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **F1** | 1 | `Z01-FIRE-ARIES` | Fire | Syntax baseline, opening SHA-256 snapshot & Port 8098 core ignition | `WOLF-Z01-ARIES-CORE` | `wolf_z01_aries` |
| **F2** | 1 | `Z02-EARTH-TAURUS` | Earth | Zero-placeholder & stub hygiene scan across active files | `WOLF-Z02-TAURUS-HYGIENE` | `wolf_z02_taurus` |
| **F3** | 2 | `Z03-AIR-GEMINI` | Air | Dual-path logic & deterministic engine tests (HLC/undo/interop) | `WOLF-Z03-GEMINI-LOGIC` | `wolf_z03_gemini` |
| **F4** | 3 | `Z04-WATER-CANCER` | Water | HTML route, `sms:`/`tel:`, `_redirects` & static asset continuity | `WOLF-Z04-CANCER-ROUTES` | `wolf_z04_cancer` |
| **F5** | 5 | `Z05-FIRE-LEO` | Fire | Mid-run SHA-256 drift backcheck against F1 baseline | `WOLF-Z05-LEO-BACKCHECK` | `wolf_z05_leo` |
| **F6** | 8 | `Z06-EARTH-VIRGO` | Earth | Charter taxonomy, header stamp & forbidden spelling audit | `WOLF-Z06-VIRGO-AUDIT` | `wolf_z06_virgo` |
| **F7** | 13 | `Z07-AIR-LIBRA` | Air | Cerberus (`8097`) `proc:keyfile` auth & blind reflex oracle trial | `WOLF-Z07-LIBRA-ORACLE` | `wolf_z07_libra` |
| **F8** | 21 | `Z08-WATER-SCORPIO` | Water | Zero tracked secrets, `.gitignore` hygiene & PQC (`mlkem768x25519`/`age`/`sops`) check | `WOLF-Z08-SCORPIO-VAULT` | `wolf_z08_scorpio` |
| **F9** | 34 | `Z09-FIRE-SAGITTARIUS` | Fire | Multi-node cluster reachability, tmux liveness & ESP32-S3 CSI UDP `5005` | `WOLF-Z09-SAGITTARIUS-MESH` | `wolf_z09_sagittarius` |
| **F10** | 55 | `Z10-EARTH-CAPRICORN` | Earth | Git `testing-ground` isolation & pre-commit branch guard | `WOLF-Z10-CAPRICORN-GIT` | `wolf_z10_capricorn` |
| **F11** | 89 | `Z11-AIR-AQUARIUS` | Air | Public HTTP `200`/`302`, Cloudflare Pages/Workers KV & tunnel check | `WOLF-Z11-AQUARIUS-EDGE` | `wolf_z11_aquarius` |
| **F12** | 144 | `Z12-WATER-PISCES` | Water | Full SHA-256 chain validation, head-hash seal & UTC warehouse archive | `WOLF-Z12-PISCES-SEAL` | `wolf_z12_pisces` |

---

## 4. Mandatory File Header Stamps & Runtime Identity

To ensure the *reason* behind a name travels permanently with the code (for humans, Git reviewers, and local AI models), every new or refactored `.py`, `.sh`, `.js`, and `.mjs` file carries a 5-line stamp at the top:

```python
# WOLF-TAXONOMY: v1.0.0
# LAYER:         L3-ZODIAC-GATE
# CANONICAL-ID:  Z01-FIRE-ARIES
# ROLE:          Core oracle verification & SHA-256 chain ignition (Port 8098)
# WHY-NAMED:     Gate 1 (F1, Fire) - first spark of every verification cycle; never spelled ARES/AERIES.
```

```javascript
// WOLF-TAXONOMY: v1.0.0
// LAYER:         L3-ZODIAC-GATE
// CANONICAL-ID:  Z01-FIRE-ARIES
// ROLE:          W.O.L.F. Fibonacci Check-and-Backcheck Gate runner
// WHY-NAMED:     Executes deterministic F1-F5 verification anchored to Zodiac sequence.
```

Every daemon status/health JSON endpoint exposes a matching `identity` object:

```json
"identity": {
  "service": "WOLF-Z01-ARIES-CORE",
  "layer": "L3-ZODIAC-GATE",
  "zodiac_slot": "Z01-FIRE-ARIES",
  "fib_step": 1,
  "why": "Gate 1 (F1, Fire): ignites reflex oracle verification and SHA-256 permanence commits."
}
```

---

## 5. Forbidden Patterns & Immutability Guardrails

| Rule ID | Severity | Blocked Pattern | Why Blocked | Canonical Replacement |
| :--- | :--- | :--- | :--- | :--- |
| `FORBID-001` | **ERROR** | `aeries` | Misspelling of `Z01-FIRE-ARIES` | `aries` / `wolf_z01_aries` |
| `FORBID-002` | **ERROR** | `WOLF-ARES`, `wolf_ares`, `ares_core`, `ares_reflex` | Greek war god collides with Zodiac Gate `Z01-FIRE-ARIES` | `WOLF-Z01-ARIES-CORE` / `z01_fire_aries_*` |
| `FORBID-003` | **WARN** | `Bay Beta`, `Bay Gamma` | Mixes Greek letters into L5 NATO phonetic bays | `Bay Bravo`, `Bay Charlie` |
| `FORBID-004` | **ERROR** | `*.bak`, `*_backup.html` | Clutters tracked repos outside staging archives | `~/wolf_staging_warehouse/<scope>_archive_<YYYYMMDDTHHMMSSZ>` |
| `FORBID-005` | **ERROR** | `BEGIN ... PRIVATE KEY` | Violates `Z08-WATER-SCORPIO` zero-tracked-secrets rule | Seal in L4 Vault (`age`/`sops`/PQC keyfile) outside Git |

### Cryptographic Immutability Rule (Entries 1–6)
Chain entries `1` through `6` recorded under legacy label `WOLF-ARES-CORE` up to `head_hash`:
`0821ab2f16f42d6172491a670d5ec230e2d6ea9bdd88fde19c6446b1b17f1a6f`
are **permanently grandfathered** as immutable cryptographic history. Never alter historical SQLite/ledger records to rename past entries; enforce `WOLF-Z01-ARIES-CORE` strictly on active source code, runtime payloads, tmux sessions, and chain entries `7+`.
