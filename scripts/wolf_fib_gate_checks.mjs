import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const ROKU_RE = /roku|192\.168\.1\.95|:8060|ROKU_IP|WOLF_TV_SEVERED/i;
const ALLOWED_2D_RE = /fx-canvas|spec-canvas|analyser|waveform|sticker|radio|c\.getContext|canvas\.getContext\('2d'\)/i;
export const COLD_STORAGE_IPS = new Set(["192.168.1.106"]);

export function checkRokuBan(rootDir, files) {
  const hits = files.filter((rel) => {
    const full = path.join(rootDir, rel);
    return fs.existsSync(full) && !fs.statSync(full).isDirectory() && ROKU_RE.test(fs.readFileSync(full, "utf8"));
  });
  return { ok: hits.length === 0, hits };
}

export function checkArena3D(rootDir) {
  const targets = ["apps/citadel/index.html", "apps/vector-arena/index.html"];
  const findings = targets.flatMap((rel) => {
    const full = path.join(rootDir, rel);
    if (!fs.existsSync(full)) return [];
    const text = fs.readFileSync(full, "utf8");
    const ctx2d = [...text.matchAll(/([^\n]*getContext\(\s*["']2d["']\s*\)[^\n]*)/g)].map((m) => m[1].trim());
    const blockers = ctx2d.filter((line) => !ALLOWED_2D_RE.test(line));
    const hasThree = /three(\.min)?\.js|WebGLRenderer/i.test(text);
    return blockers.length || !hasThree ? [{ file: rel, blockers, hasThree }] : [];
  });
  return { ok: findings.length === 0, findings };
}

export function checkTermuxEnv() {
  const tmpDir = process.env.TMPDIR || path.join(process.env.HOME || "", ".cache");
  try {
    fs.mkdirSync(tmpDir, { recursive: true });
    const probe = path.join(tmpDir, ".wolf_write_probe");
    fs.writeFileSync(probe, "ok");
    fs.unlinkSync(probe);
    return { ok: true, tmpDir };
  } catch (err) {
    return { ok: false, tmpDir, error: err.message };
  }
}

export function checkHttp(url) {
  try {
    const status = Number(execFileSync("curl", ["-sS", "-o", "/dev/null", "-w", "%{http_code}", url], { encoding: "utf8", timeout: 10000 }).trim()) || 0;
    return { ok: status === 200, status, url };
  } catch (err) {
    return { ok: false, status: 0, url, error: err.message };
  }
}

export function checkMeshPolicy(ips = ["192.168.1.92", "192.168.1.94", "192.168.1.104", "192.168.1.106"]) {
  return ips.map((ip) => {
    const isCold = COLD_STORAGE_IPS.has(ip);
    try {
      execFileSync("bash", ["-c", `timeout 1 bash -c ':</dev/tcp/${ip}/8022' 2>/dev/null`], { stdio: "pipe" });
      return { ip, status: isCold ? "COLD_STORAGE_ONLINE_ALERT" : "UP" };
    } catch {
      return { ip, status: isCold ? "COLD_STORAGE_ISOLATED" : "DOWN" };
    }
  });
}
