#!/usr/bin/env python3
"""
W.O.L.F. Sky Sentinel Touch-Lock Manager & Structural Auditor (v2.2)
Stdlib-only, Termux-safe, idempotent apply/check gate with backup rollback,
depth-grid/zoom contract, and runtime geometry sync.
"""
from __future__ import annotations

import argparse
import hashlib
import html.parser
import json
import os
import pathlib
import re
import shutil
import stat
import sys
import tempfile
import time
from typing import Any

LOCK_STYLE_ID = "wolf-touch-lock"
SYNC_SCRIPT_ID = "wolf-touch-sync"
EXTERNAL_LINK_ID = "wolf-touch-lock-link"
DEFAULT_RECEIPT = ".artifacts/wolf_touch_receipt.json"

CSS_LOCK_BODY = """/* Sky Sentinel touch-target, cascade, & HUD geometry lock (v2.2) */
:root {
  --wolf-touch-standard: 48px;
  --wolf-touch-primary: 56px;
  --wolf-touch-glove: 65px;
  --wolf-touch-active: var(--wolf-touch-standard);
  --wolf-hud-gap: 12px;
  --wolf-hud-top-h: 82px;
  --wolf-hud-bottom-h: 76px;
  --wolf-depth-grid-step: 1;
  --wolf-zoom-scale: 1.00;
  --wolf-safe-top: env(safe-area-inset-top, 0px);
  --wolf-safe-right: env(safe-area-inset-right, 0px);
  --wolf-safe-bottom: env(safe-area-inset-bottom, 0px);
  --wolf-safe-left: env(safe-area-inset-left, 0px);
  --wolf-z-canvas: 0;
  --wolf-z-hud: 20;
  --wolf-z-drawer: 30;
  --wolf-z-modal: 40;
}

@media (pointer: coarse) {
  :root {
    --wolf-touch-active: var(--wolf-touch-primary);
  }
}

:root[data-touch-mode="glove"] {
  --wolf-touch-active: var(--wolf-touch-glove);
}

:where(canvas) {
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
}

.hud-top,
.hud-bottom {
  box-sizing: border-box;
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--wolf-hud-gap);
  padding-left: max(12px, var(--wolf-safe-left));
  padding-right: max(12px, var(--wolf-safe-right));
  pointer-events: none;
  z-index: var(--wolf-z-hud);
}

.hud-top {
  padding-top: max(10px, var(--wolf-safe-top));
}

.hud-bottom {
  padding-bottom: max(12px, var(--wolf-safe-bottom));
}

.hud-top :is(button, a, summary, input, select, [role="button"], [role="switch"], .wolf-hud-interactive),
.hud-bottom :is(button, a, summary, input, select, [role="button"], [role="switch"], .wolf-hud-interactive),
#wolf-replay-bar:not([data-background-window="true"]) {
  pointer-events: auto;
}

#a11y-list-drawer,
.guide-drawer,
#guide-drawer,
.wolf-drawer-stack {
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  flex-wrap: nowrap;
  gap: var(--wolf-hud-gap);
  overflow-y: auto;
  overscroll-behavior: contain;
  -webkit-overflow-scrolling: touch;
  padding-left: max(12px, var(--wolf-safe-left));
  padding-right: max(12px, var(--wolf-safe-right));
  padding-bottom: max(14px, var(--wolf-safe-bottom));
  z-index: var(--wolf-z-drawer);
}

.guide-drawer,
#guide-drawer {
  top: calc(var(--wolf-hud-top-h) + 8px);
  max-height: calc(100dvh - var(--wolf-hud-top-h) - var(--wolf-hud-bottom-h) - 24px);
}

#btn-close-a11y-list,
#btn-close-guide {
  min-height: var(--wolf-touch-active);
  min-width: var(--wolf-touch-active);
  padding: 10px 14px;
}

.hud-top :is(button, a, [role="button"], [role="switch"]),
.hud-bottom :is(button, a, [role="button"], [role="switch"]),
#wolf-replay-bar:not([data-background-window="true"]) :is(button, a, [role="button"], [role="switch"]),
#a11y-list-drawer :is(button, a, [role="button"], [role="switch"]),
.guide-drawer :is(button, a, [role="button"], [role="switch"]),
#guide-drawer :is(button, a, [role="button"], [role="switch"]),
.wolf-toggle,
summary.wolf-toggle {
  box-sizing: border-box;
  flex-shrink: 0;
  min-height: var(--wolf-touch-active);
  min-width: var(--wolf-touch-active);
  padding: 10px 14px;
  touch-action: manipulation;
  -webkit-tap-highlight-color: transparent;
}

:is(.hud-top, .hud-bottom, #wolf-replay-bar:not([data-background-window="true"])) .wolf-primary-action {
  min-height: var(--wolf-touch-glove);
  min-width: var(--wolf-touch-glove);
  padding: 12px 18px;
}

:is(.hud-top, .hud-bottom, .guide-drawer, #guide-drawer) .wolf-compact {
  position: relative;
  min-height: 36px;
  min-width: 36px;
  padding: 6px 10px;
}

:is(.hud-top, .hud-bottom, .guide-drawer, #guide-drawer) .wolf-compact::after {
  content: "";
  position: absolute;
  inset: -6px;
}

:is(.wolf-toggle, summary.wolf-toggle, [role="switch"], button, a)[aria-pressed="true"] {
  outline: 2px solid currentColor;
  outline-offset: 2px;
  box-shadow: inset 0 0 0 2px currentColor;
  font-weight: 700;
}

:is(
  .hud-top :is(button, a, summary, input, select, [role="button"], [role="switch"]),
  .hud-bottom :is(button, a, summary, input, select, [role="button"], [role="switch"]),
  #wolf-replay-bar :is(button, a, [role="button"], [role="switch"]),
  #a11y-list-drawer :is(button, a, [role="button"], [role="switch"]),
  .guide-drawer :is(button, a, [role="button"], [role="switch"]),
  #guide-drawer :is(button, a, [role="button"], [role="switch"]),
  .wolf-toggle,
  summary.wolf-toggle
):focus-visible {
  outline: 3px solid currentColor;
  outline-offset: 3px;
}

#wolf-replay-bar[data-background-window="true"] {
  display: none !important;
  visibility: hidden !important;
  pointer-events: none !important;
}"""

JS_SYNC_BODY = """(() => {
  const root = document.documentElement;
  const syncHudMetrics = () => {
    const topEl = document.querySelector(".hud-top");
    const botEl = document.querySelector(".hud-bottom");
    if (topEl) {
      const h = Math.ceil(topEl.getBoundingClientRect().height);
      if (h > 0) root.style.setProperty("--wolf-hud-top-h", `${h}px`);
    }
    if (botEl) {
      const h = Math.ceil(botEl.getBoundingClientRect().height);
      if (h > 0) root.style.setProperty("--wolf-hud-bottom-h", `${h}px`);
    }
  };

  const syncReplayInert = () => {
    const bar = document.getElementById("wolf-replay-bar");
    if (!bar) return;
    const hidden = bar.getAttribute("data-background-window") === "true";
    try {
      if ("inert" in bar) bar.inert = hidden;
    } catch (_) {}
    if (hidden) bar.setAttribute("aria-hidden", "true");
    else bar.removeAttribute("aria-hidden");
  };

  const init = () => {
    syncHudMetrics();
    syncReplayInert();
    if ("ResizeObserver" in window) {
      const ro = new ResizeObserver(syncHudMetrics);
      document.querySelectorAll(".hud-top, .hud-bottom").forEach((el) => ro.observe(el));
    }
    window.addEventListener("resize", syncHudMetrics, { passive: true });
    window.addEventListener("orientationchange", syncHudMetrics, { passive: true });
    window.addEventListener("keydown", (e) => {
      const tag = (e.target && e.target.tagName) || "";
      if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
      if (!window.__wolfSkyView) return;
      if (e.key === "=" || e.key === "+") window.__wolfSkyView.zoom(0.25);
      else if (e.key === "-" || e.key === "_") window.__wolfSkyView.zoom(-0.25);
      else if (e.key === "0") window.__wolfSkyView.resetZoom();
      else if (e.key.toLowerCase() === "g") window.__wolfSkyView.cycleGrid();
    }, { passive: true });
    const bar = document.getElementById("wolf-replay-bar");
    if (bar && "MutationObserver" in window) {
      const mo = new MutationObserver(syncReplayInert);
      mo.observe(bar, { attributes: true, attributeFilter: ["data-background-window"] });
    }
    if (new URLSearchParams(window.location.search).get("wolf_audit") === "1") {
      requestAnimationFrame(() => {
        const report = window.__wolfTouchAudit();
        console.group("[WOLF-TOUCH-AUDIT]", report.pass ? "PASS" : "FAIL");
        console.table(report.checks);
        if (report.undersized.length) console.table(report.undersized);
        console.groupEnd();
      });
    }
  };

  window.__wolfTouchAudit = (minTargetPx = 48) => {
    const vw = document.documentElement.clientWidth;
    const sw = document.documentElement.scrollWidth;
    const overflowOk = sw <= vw + 1;

    const topEl = document.querySelector(".hud-top");
    const drawerEl = document.querySelector(".guide-drawer, #guide-drawer");
    let drawerClearanceOk = true;
    let drawerDetail = "not visible";
    if (topEl && drawerEl && getComputedStyle(drawerEl).display !== "none") {
      const topBottom = topEl.getBoundingClientRect().bottom;
      const drawerTop = drawerEl.getBoundingClientRect().top;
      drawerClearanceOk = drawerTop >= topBottom - 1;
      drawerDetail = `drawerTop=${Math.round(drawerTop)}px vs hudBottom=${Math.round(topBottom)}px`;
    }

    const replayBar = document.getElementById("wolf-replay-bar");
    let replayOk = true;
    let replayDetail = "not present or active";
    if (replayBar && replayBar.getAttribute("data-background-window") === "true") {
      const disp = getComputedStyle(replayBar).display;
      const inertFlag = Boolean(replayBar.inert) || replayBar.getAttribute("aria-hidden") === "true";
      replayOk = disp === "none" && inertFlag;
      replayDetail = `display=${disp}, inert=${Boolean(replayBar.inert)}, ariaHidden=${replayBar.getAttribute("aria-hidden")}`;
    }

    const selector = [
      ".hud-top :is(button, a, [role='button'], [role='switch'])",
      ".hud-bottom :is(button, a, [role='button'], [role='switch'])",
      "#wolf-replay-bar:not([data-background-window='true']) :is(button, a)",
      ".guide-drawer :is(button, a)",
      "#guide-drawer :is(button, a)"
    ].join(", ");

    const undersized = [];
    document.querySelectorAll(selector).forEach((el) => {
      const cs = getComputedStyle(el);
      if (cs.display === "none" || cs.visibility === "hidden") return;
      const rect = el.getBoundingClientRect();
      if (rect.width === 0 && rect.height === 0) return;
      const expand = el.classList.contains("wolf-compact") ? 12 : 0;
      const effW = Math.round(rect.width + expand);
      const effH = Math.round(rect.height + expand);
      if (effW < minTargetPx || effH < minTargetPx) {
        undersized.push({
          tag: el.tagName.toLowerCase(),
          id: el.id || "",
          cls: typeof el.className === "string" ? el.className.trim() : "",
          width: effW,
          height: effH
        });
      }
    });

    const checks = [
      { check: "horizontal_overflow", pass: overflowOk, detail: `scrollWidth=${sw} clientWidth=${vw}` },
      { check: "drawer_top_clearance", pass: drawerClearanceOk, detail: drawerDetail },
      { check: "background_replay_hidden", pass: replayOk, detail: replayDetail },
      { check: "touch_targets_min", pass: undersized.length === 0, detail: `undersized=${undersized.length} (min=${minTargetPx}px)` }
    ];
    return { pass: checks.every((c) => c.pass), checks, undersized };
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();"""


def build_css(layered: bool) -> str:
    if not layered:
        return CSS_LOCK_BODY
    indented = "\n".join(("  " + line if line else "") for line in CSS_LOCK_BODY.splitlines())
    return f"@layer wolf.lock {{\n{indented}\n}}"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ensure_viewport_fit_cover(html_text: str) -> tuple[str, bool]:
    meta_re = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
    changed = False

    def _patch_meta(match: re.Match[str]) -> str:
        nonlocal changed
        tag = match.group(0)
        if not re.search(r'\bname\s*=\s*["\']viewport["\']', tag, re.IGNORECASE):
            return tag
        content_re = re.compile(r'(\bcontent\s*=\s*)(["\'])(.*?)\2', re.IGNORECASE | re.DOTALL)
        cm = content_re.search(tag)
        if not cm:
            return tag
        content_val = cm.group(3)
        if "viewport-fit=cover" in content_val.replace(" ", "").lower():
            return tag
        sep = ", " if content_val.strip() and not content_val.strip().endswith(",") else ""
        new_content = f"{content_val.strip()}{sep}viewport-fit=cover"
        changed = True
        return content_re.sub(lambda m: f"{m.group(1)}{m.group(2)}{new_content}{m.group(2)}", tag, count=1)

    updated = meta_re.sub(_patch_meta, html_text)
    return updated, changed


def upsert_block(
    html_text: str,
    pattern: re.Pattern[str],
    replacement: str,
    preferred_anchor: str,
    fallback_anchor: str,
) -> tuple[str, str]:
    if pattern.search(html_text):
        updated = pattern.sub(lambda _: replacement, html_text, count=1)
        return updated, "UPDATED"
    anchor_re = re.compile(re.escape(preferred_anchor), re.IGNORECASE)
    if anchor_re.search(html_text):
        updated = anchor_re.sub(lambda m: f"{replacement}\n{m.group(0)}", html_text, count=1)
        return updated, "ADDED"
    fb_re = re.compile(re.escape(fallback_anchor), re.IGNORECASE)
    if fb_re.search(html_text):
        updated = fb_re.sub(lambda m: f"{replacement}\n{m.group(0)}", html_text, count=1)
        return updated, "ADDED_FALLBACK"
    raise SystemExit(f"ABORT: missing both {preferred_anchor} and {fallback_anchor}")


def atomic_write_preserve_mode(path: pathlib.Path, content: str) -> bool:
    existing = path.read_text(encoding="utf-8") if path.exists() else None
    if existing == content:
        return False
    orig_mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
        os.chmod(tmp_name, orig_mode)
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    return True


def save_backup(path: pathlib.Path, sha_prefix: str) -> pathlib.Path:
    backup_dir = pathlib.Path(".artifacts/backups")
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    dest = backup_dir / f"{path.name}.{ts}.{sha_prefix}.bak"
    shutil.copy2(path, dest)
    return dest


class DeepTouchAuditor(html.parser.HTMLParser):
    WATCH_PROPS = {
        "min-height", "min-width", "padding", "padding-top", "padding-bottom",
        "padding-left", "padding-right", "top", "display", "pointer-events", "touch-action",
    }
    HUD_SELECTORS = (
        ".hud-top", ".hud-bottom", "#wolf-replay-bar", "#a11y-list-drawer",
        ".guide-drawer", "#guide-drawer", ".wolf-drawer-stack", ".wolf-toggle",
    )

    def __init__(self) -> None:
        super().__init__()
        self.has_viewport_fit = False
        self.inline_hits: list[dict[str, Any]] = []
        self.lock_count = 0
        self.sync_count = 0
        self.seen_lock = False
        self.downstream_style_blocks = 0
        self.unlayered_other_styles = 0
        self.lock_uses_layer = False
        self.important_conflicts: list[str] = []
        self._in_style = False
        self._current_style_id = ""
        self._style_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if t == "meta" and attr_map.get("name", "").lower() == "viewport":
            if "viewport-fit=cover" in attr_map.get("content", "").replace(" ", "").lower():
                self.has_viewport_fit = True
        if t == "link" and attr_map.get("id") == EXTERNAL_LINK_ID:
            self.lock_count += 1
            self.seen_lock = True
        if t == "script" and attr_map.get("id") == SYNC_SCRIPT_ID:
            self.sync_count += 1
        if t == "style":
            self._in_style = True
            self._current_style_id = attr_map.get("id", "")
            self._style_buf = []
            if self._current_style_id == LOCK_STYLE_ID:
                self.lock_count += 1
                self.seen_lock = True
            elif self.seen_lock:
                self.downstream_style_blocks += 1

        style_val = attr_map.get("style", "")
        if style_val:
            matched = []
            for decl in style_val.split(";"):
                if ":" not in decl:
                    continue
                prop = decl.split(":", 1)[0].strip().lower()
                if prop in self.WATCH_PROPS:
                    matched.append(prop)
            is_hud_target = (
                t in {"button", "summary", "input", "select", "label"}
                or attr_map.get("id", "").startswith(("wolf-", "btn-close-"))
                or any(c.startswith(("hud-", "wolf-", "guide-")) for c in attr_map.get("class", "").split())
            )
            if matched and is_hud_target:
                ident = (
                    f"#{attr_map['id']}"
                    if attr_map.get("id")
                    else (f".{attr_map['class'].split()[0]}" if attr_map.get("class") else "")
                )
                self.inline_hits.append({"element": f"{t}{ident}", "props": sorted(set(matched))})

    def handle_data(self, data: str) -> None:
        if self._in_style:
            self._style_buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "style" and self._in_style:
            css = "".join(self._style_buf)
            if self._current_style_id == LOCK_STYLE_ID:
                if "@layer" in css:
                    self.lock_uses_layer = True
            elif "@layer" not in css and css.strip():
                self.unlayered_other_styles += 1

            clean_css = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
            for block in re.finditer(r"([^{}]+)\{([^{}]+)\}", clean_css):
                selector, body = block.group(1).strip(), block.group(2)
                if (
                    self._current_style_id != LOCK_STYLE_ID
                    and "!important" in body.lower()
                    and any(tok in selector for tok in self.HUD_SELECTORS)
                ):
                    self.important_conflicts.append(selector.replace("\n", " "))

            self._in_style = False
            self._current_style_id = ""
            self._style_buf = []


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply and audit Sky Sentinel #wolf-touch-lock.")
    parser.add_argument("--file", default="apps/sky_sentinel/index.html", help="Target HTML file")
    parser.add_argument("--check", action="store_true", help="Dry-run verification only (no writes)")
    parser.add_argument("--fix-viewport", action="store_true", help="Ensure viewport-fit=cover in <meta name='viewport'>")
    parser.add_argument("--external-css", action="store_true", help="Write wolf-touch-lock.css and inject <link>")
    parser.add_argument("--layered", action="store_true", help="Wrap lock CSS in @layer wolf.lock")
    parser.add_argument("--strict", action="store_true", help="Fail on inline style hits or !important HUD conflicts")
    parser.add_argument("--no-backup", action="store_true", help="Skip pre-write backup snapshot")
    parser.add_argument("--receipt", default=DEFAULT_RECEIPT, help="Path to write JSON verification receipt")
    args = parser.parse_args()

    html_path = pathlib.Path(args.file)
    if not html_path.is_file():
        print(f"ERROR: file not found: {html_path}", file=sys.stderr)
        return 2

    raw_html = html_path.read_text(encoding="utf-8")
    before_sha = sha256_text(raw_html)
    updated = raw_html
    viewport_patched = False

    if args.fix_viewport:
        updated, viewport_patched = ensure_viewport_fit_cover(updated)

    css_text = build_css(layered=args.layered)
    css_action = "SKIPPED"
    css_file_path = html_path.parent / "wolf-touch-lock.css"

    style_re = re.compile(rf'<style\b[^>]*\bid=["\']{LOCK_STYLE_ID}["\'][^>]*>.*?</style>', re.DOTALL | re.IGNORECASE)
    link_re = re.compile(rf'<link\b[^>]*\bid=["\']{EXTERNAL_LINK_ID}["\'][^>]*/?>', re.IGNORECASE)
    script_re = re.compile(rf'<script\b[^>]*\bid=["\']{SYNC_SCRIPT_ID}["\'][^>]*>.*?</script>', re.DOTALL | re.IGNORECASE)

    if args.external_css:
        css_hash = sha256_text(css_text)[:10]
        link_tag = f'<link id="{EXTERNAL_LINK_ID}" rel="stylesheet" href="wolf-touch-lock.css?v={css_hash}">'
        updated = style_re.sub("", updated)
        updated, lock_action = upsert_block(updated, link_re, link_tag, "</head>", "</body>")
        if not args.check:
            if css_file_path.exists() and not args.no_backup:
                save_backup(css_file_path, sha256_text(css_file_path.read_text(encoding="utf-8"))[:12])
            wrote_css = atomic_write_preserve_mode(css_file_path, css_text + "\n")
            css_action = "WRITTEN" if wrote_css else "UNCHANGED"
        else:
            existing_css = css_file_path.read_text(encoding="utf-8") if css_file_path.exists() else ""
            css_action = "DRIFT" if existing_css != (css_text + "\n") else "MATCH"
    else:
        updated = link_re.sub("", updated)
        style_block = f'<style id="{LOCK_STYLE_ID}">\n{css_text}\n</style>'
        updated, lock_action = upsert_block(updated, style_re, style_block, "</head>", "</body>")

    sync_block = f'<script id="{SYNC_SCRIPT_ID}">\n{JS_SYNC_BODY}\n</script>'
    updated, sync_action = upsert_block(updated, script_re, sync_block, "</body>", "</html>")

    after_sha = sha256_text(updated)
    html_drifted = before_sha != after_sha
    backup_path = ""

    if args.check:
        write_status = "DRIFT" if html_drifted else "CLEAN"
    else:
        if html_drifted and not args.no_backup:
            backup_path = str(save_backup(html_path, before_sha[:12]))
        wrote = atomic_write_preserve_mode(html_path, updated)
        write_status = "WRITTEN" if wrote else "UNCHANGED"

    auditor = DeepTouchAuditor()
    auditor.feed(updated)
    cascade_inversion = auditor.lock_uses_layer and auditor.unlayered_other_styles > 0

    violations: list[str] = []
    if args.check and (html_drifted or css_action == "DRIFT"):
        violations.append("LOCK_DRIFT_DETECTED")
    if not auditor.has_viewport_fit:
        violations.append("MISSING_VIEWPORT_FIT_COVER")
    if auditor.lock_count != 1:
        violations.append(f"EXPECTED_1_LOCK_FOUND_{auditor.lock_count}")
    if auditor.sync_count != 1:
        violations.append(f"EXPECTED_1_SYNC_FOUND_{auditor.sync_count}")
    if cascade_inversion:
        violations.append("CASCADE_INVERSION_LAYERED_LOCK_WITH_UNLAYERED_STYLES")
    if args.strict and auditor.downstream_style_blocks > 0:
        violations.append(f"DOWNSTREAM_STYLE_SHADOWING_{auditor.downstream_style_blocks}")
    if args.strict and auditor.inline_hits:
        violations.append(f"INLINE_STYLE_HITS_{len(auditor.inline_hits)}")
    if args.strict and auditor.important_conflicts:
        violations.append(f"IMPORTANT_HUD_CONFLICTS_{len(auditor.important_conflicts)}")

    report = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "file": str(html_path),
        "backup": backup_path,
        "mode": "CHECK" if args.check else "APPLY",
        "write_status": write_status,
        "lock_action": lock_action,
        "sync_action": sync_action,
        "external_css_action": css_action,
        "viewport_patched": viewport_patched,
        "sha256_before": before_sha,
        "sha256_after": after_sha,
        "viewport_fit_cover": auditor.has_viewport_fit,
        "cascade_inversion": cascade_inversion,
        "downstream_style_blocks": auditor.downstream_style_blocks,
        "important_conflicts": auditor.important_conflicts,
        "inline_style_hits": auditor.inline_hits,
        "violations": violations,
        "pass": len(violations) == 0,
    }

    if args.receipt:
        receipt_path = pathlib.Path(args.receipt)
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_preserve_mode(receipt_path, json.dumps(report, indent=2) + "\n")

    print(f"MODE={report['mode']} STATUS={write_status} LOCK={lock_action} SYNC={sync_action}")
    print(f"SHA256_BEFORE={before_sha[:16]} SHA256_AFTER={after_sha[:16]}")
    print(f"VIEWPORT_FIT_COVER={auditor.has_viewport_fit}")
    print(f"CASCADE_INVERSION={cascade_inversion}")
    print(f"DOWNSTREAM_STYLE_BLOCKS={auditor.downstream_style_blocks}")
    print(f"IMPORTANT_CONFLICTS={len(auditor.important_conflicts)}")
    for sel in auditor.important_conflicts:
        print(f"  !important conflict: {sel}")
    print(f"INLINE_STYLE_HITS={len(auditor.inline_hits)}")
    for hit in auditor.inline_hits:
        print(f"  {hit['element']}: {', '.join(hit['props'])}")
    print(f"RESULT={'PASS' if report['pass'] else 'FAIL'} VIOLATIONS={','.join(violations) or 'NONE'}")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
