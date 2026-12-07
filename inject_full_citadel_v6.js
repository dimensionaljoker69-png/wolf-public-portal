// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
const fs = require("fs");
const path = require("path");

const ROOT = "/data/data/com.termux/files/home/git_prod/Zeus";
const TARGETS = [
  path.join(ROOT, "apps/citadel/index.html"),
  path.join(ROOT, "apps/forge/citadel/index.html")
];

const V6_RUNTIME = `
  /* ==================== CITADEL V6 FULL ENGINE, GALAXY & HUD ==================== */
  window.CitadelV6 = window.CitadelV6 || (function () {
    const config = {
      showLegalMoves: false,
      moveCooldownMs: 150,
      turnSwapDelayMs: 110,
      godModeBurnTurns: 3,
      galaxyEnabled: true
    };

    function rollUnbiasedInt(min, max, extraSalt = 0) {
      const span = max - min + 1;
      const maxSafe = Math.floor(0x100000000 / span) * span;
      const buf = new Uint32Array(1);
      let raw = 0;

      if (globalThis.crypto && globalThis.crypto.getRandomValues) {
        do {
          globalThis.crypto.getRandomValues(buf);
          raw = buf[0];
        } while (raw >= maxSafe);
      } else {
        raw = Math.floor(Math.random() * maxSafe);
      }

      const timeJitter = Math.floor((performance.now() * 1000) % span);
      const mixed = (raw ^ (extraSalt >>> 0) ^ timeJitter) >>> 0;
      return min + (mixed % span);
    }

    function rollClashDice(attackerVal, defenderVal, salt = 0) {
      const d20 = rollUnbiasedInt(1, 20, salt);
      const tensRaw = rollUnbiasedInt(0, 9, salt ^ 0x9e3779b9);
      const tensDisplay = tensRaw === 0 ? "00" : String(tensRaw * 10);
      const isGodSurge = tensRaw === 0;
      const targetDC = Math.max(2, Math.min(19, 10 + (defenderVal - attackerVal)));

      return {
        d20,
        tensRaw,
        tensDisplay,
        isGodSurge,
        targetDC,
        success: d20 >= targetDC
      };
    }

    function canCastle(board, color, side, movedFlags, isSquareAttacked) {
      const row = color === "white" ? 7 : 0;
      const isKingSide = side === "kingside";
      const rookCol = isKingSide ? 7 : 0;
      const clearCols = isKingSide ? [5, 6] : [1, 2, 3];
      const passCols = isKingSide ? [4, 5, 6] : [4, 3, 2];
      const opp = color === "white" ? "black" : "white";

      if (movedFlags && (movedFlags[color + "_K"] || movedFlags[color + "_R_" + side])) {
        return false;
      }
      const rook = board[row] && board[row][rookCol];
      if (!rook || rook.type !== "R" || rook.color !== color) return false;

      for (const c of clearCols) {
        if (board[row][c] !== null) return false;
      }
      for (const c of passCols) {
        if (typeof isSquareAttacked === "function" && isSquareAttacked(board, row, c, opp)) {
          return false;
        }
      }
      return true;
    }

    function evaluateEndgameState(board, activeColor, hasLegalMoves, kingCapturedColor = null) {
      if (kingCapturedColor) {
        return {
          over: true,
          reason: "KING_CAPTURED",
          winner: kingCapturedColor === "white" ? "black" : "white"
        };
      }

      let whiteNonKing = 0;
      let blackNonKing = 0;
      let whiteKingPos = null;
      let blackKingPos = null;

      for (let r = 0; r < 8; r++) {
        for (let c = 0; c < 8; c++) {
          const p = board[r] && board[r][c];
          if (!p) continue;
          if (p.type === "K") {
            if (p.color === "white") whiteKingPos = [r, c];
            else blackKingPos = [r, c];
          } else {
            if (p.color === "white") whiteNonKing++;
            else blackNonKing++;
          }
        }
      }

      if (!whiteKingPos || !blackKingPos) {
        return {
          over: true,
          reason: "KING_CAPTURED",
          winner: whiteKingPos ? "white" : "black"
        };
      }
      if (whiteNonKing === 0 && blackNonKing > 0) {
        return { over: true, reason: "BARE_KING_LOSS", winner: "black" };
      }
      if (blackNonKing === 0 && whiteNonKing > 0) {
        return { over: true, reason: "BARE_KING_LOSS", winner: "white" };
      }
      if (whiteNonKing === 0 && blackNonKing === 0) {
        return { over: true, reason: "STALEMATE_BARE_KINGS", winner: "draw" };
      }
      if (!hasLegalMoves) {
        return {
          over: true,
          reason: "NO_LEGAL_MOVES",
          winner: activeColor === "white" ? "black" : "white"
        };
      }
      return { over: false, reason: null, winner: null };
    }

    function ensureStickyDiceCard() {
      let card = document.getElementById("wolf-sticky-dice-card");
      if (!card) {
        card = document.createElement("div");
        card.id = "wolf-sticky-dice-card";
        card.style.cssText =
          "position:fixed;right:14px;bottom:14px;z-index:9999;max-width:290px;" +
          "padding:10px 12px;border-radius:8px;background:rgba(12,16,24,0.92);" +
          "border:1px solid rgba(255,209,102,0.55);color:#f4f6fa;font-size:12px;" +
          "display:none;backdrop-filter:blur(6px);";
        document.body.appendChild(card);
      }
      return card;
    }

    function showDiceBattleCard({ attacker, defender, targetDC, roll = null }) {
      const card = ensureStickyDiceCard();
      card.style.display = "block";
      card.innerHTML = roll
        ? "<div><strong>" + attacker + " vs " + defender + "</strong> (DC " + targetDC + ")</div>" +
          "<div>d20: <b>" + roll.d20 + "</b> | Tens: <b>" + roll.tensDisplay + "</b>" +
          (roll.isGodSurge ? " [GOD SURGE]" : "") + "</div>" +
          "<div>" + (roll.success ? "Capture Landed" : "Clash Repelled") + "</div>"
        : "<div><strong>" + attacker + " vs " + defender + "</strong> — Target DC <b>" + targetDC + "</b></div>" +
          "<div>d20 beats DC to capture; <b>00</b> ignites 3-turn God Mode surge.</div>";
    }

    function clearDiceBattleCard() {
      const card = document.getElementById("wolf-sticky-dice-card");
      if (card) {
        card.style.display = "none";
        card.innerHTML = "";
      }
    }

    function installCosmicGalaxy(scene) {
      if (!scene || !window.THREE || !config.galaxyEnabled) return null;
      if (scene.getObjectByName("cosmicGalaxyVoid")) return scene.getObjectByName("cosmicGalaxyVoid");

      const THREE = window.THREE;
      const starCount = 3200;
      const positions = new Float32Array(starCount * 3);
      const colors = new Float32Array(starCount * 3);
      const c1 = new THREE.Color(0x9d4edd);
      const c2 = new THREE.Color(0x00f5d4);
      const c3 = new THREE.Color(0xffd166);

      for (let i = 0; i < starCount; i++) {
        const radius = Math.pow(Math.random(), 1.8) * 110 + 10;
        const spin = radius * 0.22;
        const arm = ((i % 3) * Math.PI * 2) / 3;
        positions[i * 3] = Math.cos(arm + spin) * radius + (Math.random() - 0.5) * radius * 0.25;
        positions[i * 3 + 1] = (Math.random() - 0.5) * 18 - 10;
        positions[i * 3 + 2] = Math.sin(arm + spin) * radius + (Math.random() - 0.5) * radius * 0.25;

        const mixed = radius < 32
          ? c1.clone().lerp(c3, Math.random())
          : c1.clone().lerp(c2, Math.min(1, radius / 110));
        colors[i * 3] = mixed.r;
        colors[i * 3 + 1] = mixed.g;
        colors[i * 3 + 2] = mixed.b;
      }

      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
      geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));

      const mat = new THREE.PointsMaterial({
        size: 0.35,
        sizeAttenuation: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        vertexColors: true,
        transparent: true,
        opacity: 0.85
      });

      const points = new THREE.Points(geo, mat);
      points.name = "cosmicGalaxyVoid";
      scene.add(points);
      return points;
    }

    function tickCosmicGalaxy(scene) {
      if (!scene || !config.galaxyEnabled) return;
      const galaxy = scene.getObjectByName("cosmicGalaxyVoid");
      if (galaxy) galaxy.rotation.y += 0.0006;
    }

    function setShowLegalMoves(enabled) {
      config.showLegalMoves = Boolean(enabled);
      if (window.citadelHUD && typeof window.citadelHUD.refresh === "function") {
        window.citadelHUD.refresh();
      }
      return config.showLegalMoves;
    }

    return {
      config,
      rollUnbiasedInt,
      rollClashDice,
      canCastle,
      evaluateEndgameState,
      showDiceBattleCard,
      clearDiceBattleCard,
      installCosmicGalaxy,
      tickCosmicGalaxy,
      setShowLegalMoves
    };
  })();
`;

for (const filePath of TARGETS) {
  if (!fs.existsSync(filePath)) {
    console.warn("Skipping missing target:", filePath);
    continue;
  }
  let src = fs.readFileSync(filePath, "utf8");
  const bakPath = path.join(ROOT, ".bak", path.basename(path.dirname(filePath)) + "_" + path.basename(filePath) + ".pre_full_v6");
  fs.mkdirSync(path.dirname(bakPath), { recursive: true });
  fs.copyFileSync(filePath, bakPath);

  if (!src.includes("window.CitadelV6")) {
    const anchor = "  const citadelHUD = {";
    if (!src.includes(anchor)) {
      throw new Error("Missing anchor in " + filePath);
    }
    src = src.replace(anchor, V6_RUNTIME + "\n" + anchor);
  }

  src = src.replace(
    "  citadelHUD.init();",
    "  window.citadelHUD = citadelHUD;\n  citadelHUD.init();"
  );

  fs.writeFileSync(filePath, src, "utf8");
  console.log("Updated:", filePath, "(backup:", bakPath + ")");
}
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
