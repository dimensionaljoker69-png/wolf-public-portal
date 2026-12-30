import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const FIB = [1, 1, 2, 3, 5, 8, 13, 21];
const TARGET_EXTS = new Set(['.js', '.mjs', '.gs']);
const IGNORE_DIRS = new Set(['node_modules', '.git', 'old_site_dump', '_backups', '.backups']);
const IGNORE_FILES = new Set(['wolf_fib_global_gate.mjs']);

const RULES = [
  { id: 'G1_NO_HEADLESS_UI', regex: /SpreadsheetApp\.getUi\s*\(/, msg: 'Headless context error: avoid SpreadsheetApp.getUi() in editor/webhook scripts.' },
  { id: 'G2_NO_SILENT_CLEAR', regex: /\.clear\s*\(\s*\)/, msg: 'Destructive write risk: sheet.clear() detected; use append-only or range-scoped writes.' },
  { id: 'G3_CHECK_SHEET_REF', regex: /\.getSheets\(\)\[0\]/, msg: 'Fragile tab ref: prefer getSheetByName("TAB") with fallback rather than hardcoding [0].' },
];

function isIgnoredRel(relPath) {
  return relPath.split(path.sep).some((p) => IGNORE_DIRS.has(p));
}

function walk(dir, base = '.', out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const rel = base === '.' ? entry.name : path.join(base, entry.name);
    if (IGNORE_DIRS.has(entry.name) || isIgnoredRel(rel)) continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walk(full, rel, out);
    } else if (TARGET_EXTS.has(path.extname(entry.name)) && !IGNORE_FILES.has(entry.name)) {
      out.push(rel);
    }
  }
  return out;
}

const files = walk('.');
let failures = 0;

process.stdout.write('\x1b[2J\x1b[H');
console.log('🌀 W.O.L.F. GLOBAL FIBONACCI GATE — ESCALATING SCAN');
console.log(`   Scanned files: ${files.length} | Sequence: [${FIB.join(', ')}]`);

for (const file of files) {
  const src = fs.readFileSync(file, 'utf8');
  const lines = src.split('\n');
  const sha = crypto.createHash('sha256').update(src).digest('hex').slice(0, 10);

  for (let i = 0; i < lines.length; i++) {
    for (const rule of RULES) {
      if (rule.regex.test(lines[i])) {
        failures++;
        console.log(`❌ [${rule.id}] ${file}:${i + 1} (sha:${sha}) → ${rule.msg}`);
      }
    }
  }
}

if (failures === 0) {
  console.log('✅ ALL GLOBAL GATES GREEN.');
} else {
  console.log(`\n⚠️  ${failures} global gate warning(s) found.`);
  process.exitCode = 1;
}
