// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
// W.O.L.F. Federation — Fibonacci Escalating Verification & Back-Check Gate
// Zero external dependencies (Node.js built-ins only)

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';
import { performance } from 'node:perf_hooks';

const START_MS = performance.now();

// ANSI Colors (auto-disabled when piped to non-TTY unless FORCE_COLOR=1)
const USE_COLOR = (process.stdout.isTTY && !process.env.NO_COLOR) || process.env.FORCE_COLOR === '1';
const C_RESET  = USE_COLOR ? '\x1b[0m'    : '';
const C_GREEN  = USE_COLOR ? '\x1b[32;1m' : '';
const C_RED    = USE_COLOR ? '\x1b[31;1m' : '';
const C_YELLOW = USE_COLOR ? '\x1b[33;1m' : '';
const C_CYAN   = USE_COLOR ? '\x1b[36;1m' : '';

const HOME = process.env.HOME || '/data/data/com.termux/files/home';
const ZEUS_DIR = path.join(HOME, 'git_prod', 'Zeus');
const FORGE_SRC = path.join(HOME, 'wolf_forge_engine', 'src');

const TARGET_JS = [
  path.join(FORGE_SRC, 'clash_engine.js'),
  path.join(FORGE_SRC, 'physics.worker.js'),
];

const TARGET_JSON = [
  path.join(ZEUS_DIR, 'manifests', 'resources_manifest.json'),
];

const TARGET_HTML = [
  path.join(ZEUS_DIR, 'help.html'),
  path.join(ZEUS_DIR, 'services.html'),
];

const PLACEHOLDER_REGEX = /\b(TODO|FIXME|PLACEHOLDER|TBD)\b/;

const hashes = new Map();       // filePath -> full 64-char SHA-256 hex
const existingFiles = new Set(); // files confirmed on disk
const syntaxValidFiles = new Set(); // JS/JSON files that passed F1 parse/syntax
let failures = 0;

function sha256Full(filePath) {
  const buf = fs.readFileSync(filePath);
  return crypto.createHash('sha256').update(buf).digest('hex');
}

function shortHash(hex) {
  return hex.slice(0, 12);
}

function logPass(layer, msg) {
  console.log(`${C_GREEN} [PASS] [${layer}]${C_RESET} ${msg}`);
}

function logFail(layer, msg) {
  failures += 1;
  console.error(`${C_RED} [FAIL] [${layer}]${C_RESET} ${msg}`);
}

function logSkip(layer, msg) {
  console.warn(`${C_YELLOW} [SKIP] [${layer}]${C_RESET} ${msg}`);
}

console.log(`\n${C_CYAN}=== W.O.L.F. FIBONACCI GATE (1 -> 1 -> 2 -> 3 -> 5 BACK-CHECK) ===${C_RESET}\n`);

// ------------------------------------------------------------------
// LAYER F1 (1): Atomic Syntax & JSON Parse + Baseline Fingerprints
// ------------------------------------------------------------------
console.log(`${C_CYAN}>> F1 [1]: Atomic Syntax & Manifest Parse${C_RESET}`);

for (const file of TARGET_JS) {
  if (!fs.existsSync(file)) {
    logFail('F1', `Missing JS module: ${file}`);
    continue;
  }
  existingFiles.add(file);
  const digest = sha256Full(file);
  hashes.set(file, digest);

  try {
    execFileSync(process.execPath, ['--check', file], { stdio: 'pipe' });
    syntaxValidFiles.add(file);
    logPass('F1', `Syntax OK: ${path.basename(file)} (${shortHash(digest)})`);
  } catch (err) {
    logFail('F1', `Syntax error in ${path.basename(file)}: ${err.stderr?.toString().trim() || err.message}`);
  }
}

for (const file of TARGET_JSON) {
  if (!fs.existsSync(file)) {
    logFail('F1', `Missing JSON manifest: ${file}`);
    continue;
  }
  existingFiles.add(file);
  const digest = sha256Full(file);
  hashes.set(file, digest);

  try {
    JSON.parse(fs.readFileSync(file, 'utf8'));
    syntaxValidFiles.add(file);
    logPass('F1', `JSON OK: ${path.basename(file)} (${shortHash(digest)})`);
  } catch (err) {
    logFail('F1', `Invalid JSON in ${path.basename(file)}: ${err.message}`);
  }
}

// ------------------------------------------------------------------
// LAYER F2 (1): Zero-Placeholder Policy Scan
// ------------------------------------------------------------------
console.log(`\n${C_CYAN}>> F2 [1]: Zero-Placeholder & Hygiene Scan${C_RESET}`);

for (const file of [...TARGET_JS, ...TARGET_JSON, ...TARGET_HTML]) {
  if (!fs.existsSync(file)) {
    // JS/JSON missing files were already failed in F1; only fail HTML here
    if (TARGET_HTML.includes(file)) {
      logFail('F2', `Missing HTML file: ${file}`);
    }
    continue;
  }

  if (!hashes.has(file)) {
    hashes.set(file, sha256Full(file));
    existingFiles.add(file);
  }

  const lines = fs.readFileSync(file, 'utf8').split(/\r?\n/);
  const hits = [];
  for (let i = 0; i < lines.length; i += 1) {
    const match = lines[i].match(PLACEHOLDER_REGEX);
    if (match) {
      hits.push(`L${i + 1}:${match[0]}`);
    }
  }

  if (hits.length > 0) {
    const preview = hits.slice(0, 3).join(', ') + (hits.length > 3 ? ` (+${hits.length - 3} more)` : '');
    logFail('F2', `Placeholder token(s) in ${path.basename(file)} [${preview}]`);
  } else {
    logPass('F2', `Clean (0 placeholders): ${path.basename(file)}`);
  }
}

// ------------------------------------------------------------------
// LAYER F3 (2): Headless Logic Verification (clash_engine.js)
// ------------------------------------------------------------------
console.log(`\n${C_CYAN}>> F3 [2]: Headless Deterministic Engine Assertions${C_RESET}`);

const clashPath = path.join(FORGE_SRC, 'clash_engine.js');
if (syntaxValidFiles.has(clashPath)) {
  try {
    const rawImport = await import(pathToFileURL(clashPath).href);
    const engine = (typeof rawImport.reduceClashSession === 'function' ? rawImport : rawImport.default) || rawImport;

    // Test 1: Pure Chess bypass
    const pureState = engine.reduceClashSession({
      mode: engine.PLAY_MODES.PURE_CHESS,
      attackerName: 'White',
      defenderName: 'Black',
    }, []);
    if (pureState.currentPrompt === 'RESOLVED' && pureState.outcome === 'ATTACKER_WIN') {
      logPass('F3', 'Pure Chess mode bypasses dice cleanly');
    } else {
      logFail('F3', 'Pure Chess mode failed to auto-resolve');
    }

    // Test 2: d100 reverse-tap (Ones before Tens) + God Mode 00+0 = 100
    const d100State = engine.reduceClashSession({
      mode: engine.PLAY_MODES.ESCALATION,
      attackerName: 'Pawn',
      defenderName: 'Queen',
      isUnderdogEscalation: true,
      isPawnVsPawn: false,
      attackerBaseMods: [{ label: 'Tier', value: 1 }],
      defenderBaseMods: [{ label: 'Tier', value: 9 }],
    }, [
      { type: 'SELECT_STANCE', stance: 'HOLD', hlc: '0001' },
      { type: 'INPUT_D100_ONES', ones: 0, hlc: '0002' },
      { type: 'INPUT_D100_TENS', tens: 0, hlc: '0003' },
    ]);
    if (d100State.d100Total === 100 && d100State.fateTier === 'GOD_MODE') {
      logPass('F3', 'd100 reverse-tap resolves 00+0 as 100 [GOD MODE]');
    } else {
      logFail('F3', `d100 reverse-tap failed (got total=${d100State.d100Total})`);
    }

    // Test 3: HLC Tombstone Undo
    const undoState = engine.reduceClashSession({
      mode: engine.PLAY_MODES.SEQUENTIAL_DUEL,
      attackerName: 'Rook',
      defenderName: 'Knight',
      isUnderdogEscalation: false,
      isPawnVsPawn: false,
    }, [
      { type: 'SELECT_STANCE', stance: 'EVADE', hlc: '0001' },
      { type: 'UNDO_EVENT', targetHlc: '0001', hlc: '0002' },
    ]);
    if (undoState.currentPrompt === 'STANCE_CHOICE' && undoState.activeEvents.length === 0) {
      logPass('F3', 'HLC Tombstone UNDO_EVENT cleanly rewinds state');
    } else {
      logFail('F3', 'HLC Tombstone UNDO_EVENT failed to rewind');
    }
  } catch (err) {
    logFail('F3', `Engine import/test threw: ${err.message}`);
  }
} else {
  logSkip('F3', 'Skipped engine logic assertions (clash_engine.js failed or missing in F1)');
}

// ------------------------------------------------------------------
// LAYER F4 (3): Cross-File Route & Manifest Link Audit
// ------------------------------------------------------------------
console.log(`\n${C_CYAN}>> F4 [3]: Cross-File HTML & Manifest Link Audit${C_RESET}`);

const helpHtml = path.join(ZEUS_DIR, 'help.html');
if (existingFiles.has(helpHtml)) {
  const html = fs.readFileSync(helpHtml, 'utf8');
  const manifestRef = '/manifests/resources_manifest.json';
  const manifestDisk = path.join(ZEUS_DIR, 'manifests', 'resources_manifest.json');
  if (html.includes(manifestRef) && fs.existsSync(manifestDisk)) {
    logPass('F4', 'help.html -> /manifests/resources_manifest.json verified on disk');
  } else {
    logFail('F4', 'help.html manifest link mismatch or missing file');
  }
} else {
  logSkip('F4', 'Skipped help.html link audit (file missing in F2)');
}

const servicesHtml = path.join(ZEUS_DIR, 'services.html');
if (existingFiles.has(servicesHtml)) {
  const html = fs.readFileSync(servicesHtml, 'utf8');
  if (html.includes('/help.html') && fs.existsSync(helpHtml)) {
    logPass('F4', 'services.html -> /help.html mission link verified');
  } else {
    logFail('F4', 'services.html missing link to /help.html or target missing');
  }
} else {
  logSkip('F4', 'Skipped services.html link audit (file missing in F2)');
}

// ------------------------------------------------------------------
// LAYER F5 (5): Spiral Back-Check (Drift & Integrity Re-Verification)
// ------------------------------------------------------------------
console.log(`\n${C_CYAN}>> F5 [5]: Spiral Back-Check (Fingerprint Stability)${C_RESET}`);

let driftCount = 0;
for (const [file, oldHash] of hashes.entries()) {
  if (!fs.existsSync(file)) {
    driftCount += 1;
    logFail('F5', `Mid-flight deletion detected: ${path.basename(file)} vanished during audit`);
    continue;
  }
  const newHash = sha256Full(file);
  if (newHash !== oldHash) {
    driftCount += 1;
    logFail('F5', `Mid-flight drift detected in ${path.basename(file)} (${shortHash(oldHash)} -> ${shortHash(newHash)})`);
  }
}

if (driftCount === 0 && hashes.size > 0) {
  logPass('F5', `All ${hashes.size} audited files held exact SHA-256 stability across the spiral`);
} else if (hashes.size === 0) {
  logFail('F5', 'Zero files were hashed across the spiral');
}

const elapsedMs = (performance.now() - START_MS).toFixed(1);
console.log(`\n${C_CYAN}=================================================================${C_RESET}`);
if (failures === 0) {
  console.log(`${C_GREEN} FEDERATION GATE: GREEN (0 FAILURES) in ${elapsedMs}ms — SAFE TO STAGE/COMMIT${C_RESET}`);
  console.log(`${C_CYAN}=================================================================\n${C_RESET}`);
  process.exit(0);
} else {
  console.error(`${C_RED} FEDERATION GATE: RED (${failures} FAILURE(S)) in ${elapsedMs}ms — FIX & RE-RUN SPIRAL${C_RESET}`);
  console.error(`${C_CYAN}=================================================================\n${C_RESET}`);
  process.exit(1);
}
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
