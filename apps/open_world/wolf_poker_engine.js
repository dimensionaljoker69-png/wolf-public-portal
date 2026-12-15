window.WolfPoker = (() => {
  const SUITS = ["♠", "♥", "♦", "♣"];
  const RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"];
  let hand = null;
  let handCount = 0;
  let aiStacks = [2500, 2500];
  let history = [];

  function buildDeck() {
    const deck = [];
    for (let s = 0; s < 4; s++) {
      for (let r = 0; r < 13; r++) {
        deck.push({ r: r + 2, rank: RANKS[r], suit: SUITS[s], red: s === 1 || s === 2 });
      }
    }
    for (let i = deck.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [deck[i], deck[j]] = [deck[j], deck[i]];
    }
    return deck;
  }

  function scoreFive(cards) {
    const vals = cards.map((c) => c.r).sort((a, b) => b - a);
    const flush = cards.every((c) => c.suit === cards[0].suit);
    const uniq = [...new Set(vals)];
    let straight = uniq.length === 5 && uniq[0] - unique[4] === 4;
    let hi = vals[0];
    if (JSON.stringify(uniqueCheck(uniq)) === "[14,5,4,3,2]") { straight = true; hi = 5; }
    const counts = {};
    vals.forEach((v) => { counts[v] = (counts[v] || 0) + 1; });
    const grp = Object.entries(counts).map(([v, c]) => ({ v: Number(v), c })).sort((a, b) => b.c - a.c || b.v - a.v);
    if (straight && flush) return { tier: 8, name: "Straight Flush", tie: [hi] };
    if (grp[0].c === 4) return { tier: 7, name: "Four of a Kind", tie: [grp[0].v, grp[1].v] };
    if (grp[0].c === 3 && grp[1].c === 2) return { tier: 6, name: "Full House", tie: [grp[0].v, grp[1].v] };
    if (flush) return { tier: 5, name: "Flush", tie: vals };
    if (straight) return { tier: 4, name: "Straight", tie: [hi] };
    if (grp[0].c === 3) return { tier: 3, name: "Three of a Kind", tie: [grp[0].v, ...grp.slice(1).map((g) => g.v)] };
    if (grp[0].c === 2 && grp[1].c === 2) return { tier: 2, name: "Two Pair", tie: [grp[0].v, grp[1].v, grp[2].v] };
    if (grp[0].c === 2) return { tier: 1, name: "One Pair", tie: [grp[0].v, ...grp.slice(1).map((g) => g.v)] };
    return { tier: 0, name: "High Card", tie: vals };
  }

  function uniqueCheck(u) { return u; }

  function cmp(a, b) {
    if (a.tier !== b.tier) return a.tier - b.tier;
    for (let i = 0; i < Math.min(a.tie.length, b.tie.length); i++) {
      if (a.tie[i] !== b.tie[i]) return a.tie[i] - b.tie[i];
    }
    return 0;
  }

  function bestHand(cards) {
    if (cards.length === 5) return scoreFive(cards);
    let best = null;
    const n = cards.length;
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        for (let k = j + 1; k < n; k++) {
          for (let l = k + 1; l < n; l++) {
            for (let m = l + 1; m < n; m++) {
              const sc = scoreFive([cards[i], cards[j], cards[k], cards[l], cards[m]]);
              if (!best || cmp(sc, best) > 0) best = sc;
            }
          }
        }
      }
    }
    return best;
  }

  function aiPower(hole, board) {
    if (board.length >= 3) return bestHand([...hole, ...board]).tier * 14 + Math.max(hole[0].r, hole[1].r);
    const pair = hole[0].r === hole[1].r ? 16 : 0;
    const suited = hole[0].suit === hole[1].suit ? 4 : 0;
    return hole[0].r + hole[1].r + pair + suited;
  }

  function cardsHtml(cards, hidden) {
    return `<div class="cards-row">${cards.map((c) =>
      hidden ? `<div class="playing-card back">WOLF</div>` : `<div class="playing-card${c.red ? " red" : ""}">${c.rank}${c.suit}</div>`
    ).join("")}</div>`;
  }

  function postChips(seat, amt) {
    const actual = Math.min(seat.chips, amt);
    seat.chips -= actual;
    seat.bet += actual;
    hand.pot += actual;
    if (seat.chips === 0) seat.allIn = true;
    return actual;
  }

  function deal(state, saveFn, mountEl) {
    handCount += 1;
    const bb = handCount >= 6 ? 200 : 100;
    const sb = Math.floor(bb / 2);
    if (state.chips < bb) state.chips = 1500;
    if (aiStacks[0] < bb) aiStacks[0] = 2500;
    if (aiStacks[1] < bb) aiStacks[1] = 2500;

    const deck = buildDeck();
    const btn = (handCount - 1) % 3;
    const seats = [
      { id: 0, name: "You (Dimensional)", style: "Operator", chips: state.chips, cards: [deck.pop(), deck.pop()], bet: 0, folded: false, allIn: false },
      { id: 1, name: "Cerberus AI", style: "Aggressive", chips: aiStacks[0], cards: [deck.pop(), deck.pop()], bet: 0, folded: false, allIn: false },
      { id: 2, name: "Aries AI", style: "Tactical", chips: aiStacks[1], cards: [deck.pop(), deck.pop()], bet: 0, folded: false, allIn: false }
    ];

    hand = { deck, seats, board: [], pot: 0, stage: "PREFLOP", btn, bb, log: [`Hand #${handCount} dealt (Blinds ${sb}/${bb} | Dealer: ${seats[btn].name}).`] };
    postChips(seats[(btn + 1) % 3], sb);
    postChips(seats[(btn + 2) % 3], bb);
    state.chips = seats[0].chips;
    saveFn();
    render(state, saveFn, mountEl);
  }

  function runAiTurns(raiseAmt) {
    const targetBet = hand.seats[0].bet;
    for (const idx of [1, 2]) {
      const s = hand.seats[idx];
      if (s.folded || s.allIn) continue;
      const pwr = aiPower(s.cards, hand.board);
      const toCall = Math.max(0, targetBet - s.bet);
      const aggr = idx === 1 ? 4 : 0;
      if (toCall > hand.bb * 3 && pwr + aggr < 22) {
        s.folded = true;
        hand.log.push(`${s.name} folds.`);
      } else {
        postChips(s, toCall);
        if (pwr + aggr >= 32 && raiseAmt === 0 && s.chips >= hand.bb) {
          const r = postChips(s, hand.bb);
          hand.log.push(`${s.name} calls ${toCall} & raises +${r}.`);
        } else {
          hand.log.push(toCall > 0 ? `${s.name} calls ${toCall}.` : `${s.name} checks.`);
        }
      }
    }
    const maxBet = Math.max(...hand.seats.filter((x) => !x.folded).map((x) => x.bet));
    const p0 = hand.seats[0];
    if (!p0.folded && !p0.allIn && p0.bet < maxBet) {
      postChips(p0, maxBet - p0.bet);
    }
  }

  function resolveShowdown(state, saveFn) {
    hand.stage = "SHOWDOWN";
    const active = hand.seats.filter((s) => !s.folded);
    const scored = active.map((s) => ({ seat: s, eval: bestHand([...s.cards, ...hand.board]) }));
    scored.sort((a, b) => cmp(b.eval, a.eval));
    const top = scored[0].eval;
    const winners = scored.filter((x) => cmp(x.eval, top) === 0);
    const share = Math.floor(hand.pot / winners.length);
    winners.forEach((w) => { w.seat.chips += share; });

    state.chips = hand.seats[0].chips;
    aiStacks = [hand.seats[1].chips, hand.seats[2].chips];

    const summary = winners.map((w) => `${w.seat.name} (${w.eval.name})`).join(" & ");
    if (winners.some((w) => w.seat.id === 0)) {
      state.xp += 150 * state.xpMult;
      state.karma += 2;
    }
    hand.log.push(`SHOWDOWN: ${summary} wins ${hand.pot} Chips!`);
    history.unshift(`#${handCount}: ${summary} (+${hand.pot})`);
    history = history.slice(0, 5);
    saveFn();
  }

  function act(mode, state, saveFn, mountEl) {
    if (!hand || hand.stage === "SHOWDOWN") return;
    const p0 = hand.seats[0];
    let raiseAmt = 0;

    if (mode === "FOLD") {
      p0.folded = true;
      hand.log.push("You folded.");
      resolveShowdown(state, saveFn);
      render(state, saveFn, mountEl);
      return;
    }
    if (mode === "RAISE") raiseAmt = hand.bb * 2;
    if (mode === "ALLIN") raiseAmt = p0.chips;
    if (raiseAmt > 0) {
      const put = postChips(p0, raiseAmt);
      hand.log.push(`You bet +${put} Chips.`);
    }

    runAiTurns(raiseAmt);
    state.chips = p0.chips;
    aiStacks = [hand.seats[1].chips, hand.seats[2].chips];

    const alive = hand.seats.filter((s) => !s.folded);
    if (alive.length === 1) {
      resolveShowdown(state, saveFn);
    } else if (hand.stage === "PREFLOP") {
      hand.board.push(hand.deck.pop(), hand.deck.pop(), hand.deck.pop());
      hand.stage = "FLOP";
    } else if (hand.stage === "FLOP") {
      hand.board.push(hand.deck.pop());
      hand.stage = "TURN";
    } else if (hand.stage === "TURN") {
      hand.board.push(hand.deck.pop());
      hand.stage = "RIVER";
    } else if (hand.stage === "RIVER") {
      resolveShowdown(state, saveFn);
    }
    saveFn();
    render(state, saveFn, mountEl);
  }

  function render(state, saveFn, mountEl) {
    const show = hand.stage === "SHOWDOWN";
    const seatCards = hand.seats.map((s, idx) => `
      <div style="padding:10px;border-radius:8px;border:1px solid ${s.folded ? "#334155" : "#38bdf8"};background:#0f172a;opacity:${s.folded ? 0.55 : 1};">
        <div style="display:flex;justify-content:space-between;font-size:0.82rem;margin-bottom:4px;">
          <strong style="color:${idx === 0 ? "#fde047" : "#38bdf8"};">${s.name}${hand.btn === idx ? " [BTN]" : ""}</strong>
          <span>${s.chips} Chips</span>
        </div>
        ${cardsHtml(s.cards, idx !== 0 && !show)}
        <div style="font-size:0.75rem;color:#94a3b8;">${s.folded ? "FOLDED" : show ? bestHand([...s.cards, ...hand.board]).name : `In Pot: ${s.bet}`}</div>
      </div>`).join("");

    mountEl.innerHTML = `
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;margin-bottom:10px;font-size:0.85rem;">
        <span>Pot: <strong style="color:#34d399;">${hand.pot} Chips</strong> | Stage: <strong>${hand.stage}</strong></span>
        <span style="color:#94a3b8;">Blinds: ${Math.floor(hand.bb / 2)}/${hand.bb}</span>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:8px;margin-bottom:10px;">${seatCards}</div>
      <div style="margin-bottom:10px;"><strong>Community Board:</strong>${hand.board.length ? cardsHtml(hand.board, false) : "<p style='color:#64748b;margin:4px 0;'>Pre-Flop</p>"}</div>
      <div style="padding:9px;border-radius:8px;background:#070d17;border:1px solid #1e293b;font-size:0.82rem;margin-bottom:10px;">
        ${hand.log.slice(-3).map((l) => `<div>&bull; ${l}</div>`).join("")}
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
        ${show
          ? `<button type="button" class="hud-btn" id="pk-deal">Deal Hand #${handCount + 1}</button>`
          : `<button type="button" class="hud-btn" id="pk-call">Check / Call</button>
             <button type="button" class="hud-btn warn" id="pk-raise">Raise ${hand.bb * 2}</button>
             <button type="button" class="hud-btn warn" id="pk-allin">All-In (${hand.seats[0].chips})</button>
             <button type="button" class="hud-btn danger" id="pk-fold">Fold</button>`}
      </div>
      ${history.length ? `<div style="font-size:0.75rem;color:#64748b;">Recent Hands: ${history.join(" | ")}</div>` : ""}`;

    const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.addEventListener("click", fn); };
    bind("pk-deal", () => deal(state, saveFn, mountEl));
    bind("pk-call", () => act("CALL", state, saveFn, mountEl));
    bind("pk-raise", () => act("RAISE", state, saveFn, mountEl));
    bind("pk-allin", () => act("ALLIN", state, saveFn, mountEl));
    bind("pk-fold", () => act("FOLD", state, saveFn, mountEl));
  }

  return { deal };
})();
