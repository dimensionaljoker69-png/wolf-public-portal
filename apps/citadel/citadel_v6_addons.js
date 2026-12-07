// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
export const CitadelV6Config = {
  showLegalMoves: false,
  moveCooldownMs: 160,
  turnSwapDelayMs: 120,
  godModeBurnTurns: 3
};

export function rollUnbiasedInt(min, max, extraSalt = 0) {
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

export function rollClashDice(attackerVal, defenderVal, salt = 0) {
  const d20 = rollUnbiasedInt(1, 20, salt);
  const tensRaw = rollUnbiasedInt(0, 9, salt ^ 0x9e3779b9);
  const tensDisplay = tensRaw === 0 ? '00' : String(tensRaw * 10);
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

export function canCastle(board, color, side, movedFlags, isSquareAttacked) {
  const row = color === 'white' ? 7 : 0;
  const isKingSide = side === 'kingside';
  const rookCol = isKingSide ? 7 : 0;
  const clearCols = isKingSide ? [5, 6] : [1, 2, 3];
  const passCols = isKingSide ? [4, 5, 6] : [4, 3, 2];
  const opp = color === 'white' ? 'black' : 'white';

  if (movedFlags[`${color}_K`] || movedFlags[`${color}_R_${side}`]) return false;

  const rook = board[row]?.[rookCol];
  if (!rook || rook.type !== 'R' || rook.color !== color) return false;

  for (const c of clearCols) {
    if (board[row][c] !== null) return false;
  }

  for (const c of passCols) {
    if (isSquareAttacked(board, row, c, opp)) return false;
  }

  return true;
}

export function evaluateEndgameState(board, activeColor, hasLegalMoves, kingCapturedColor = null) {
  if (kingCapturedColor) {
    return {
      over: true,
      reason: 'KING_CAPTURED',
      winner: kingCapturedColor === 'white' ? 'black' : 'white'
    };
  }

  let whiteNonKing = 0;
  let blackNonKing = 0;
  let whiteKingPos = null;
  let blackKingPos = null;

  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      const p = board[r][c];
      if (!p) continue;
      if (p.type === 'K') {
        if (p.color === 'white') whiteKingPos = [r, c];
        else blackKingPos = [r, c];
      } else {
        if (p.color === 'white') whiteNonKing++;
        else blackNonKing++;
      }
    }
  }

  if (!whiteKingPos || !blackKingPos) {
    return {
      over: true,
      reason: 'KING_CAPTURED',
      winner: whiteKingPos ? 'white' : 'black'
    };
  }

  if (whiteNonKing === 0 && blackNonKing > 0) {
    return { over: true, reason: 'BARE_KING_LOSS', winner: 'black' };
  }
  if (blackNonKing === 0 && whiteNonKing > 0) {
    return { over: true, reason: 'BARE_KING_LOSS', winner: 'white' };
  }
  if (whiteNonKing === 0 && blackNonKing === 0) {
    return { over: true, reason: 'STALEMATE_BARE_KINGS', winner: 'draw' };
  }

  if (!hasLegalMoves) {
    return {
      over: true,
      reason: 'NO_LEGAL_MOVES',
      winner: activeColor === 'white' ? 'black' : 'white'
    };
  }

  return { over: false, reason: null, winner: null };
}
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
