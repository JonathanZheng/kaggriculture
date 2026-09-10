"""v50 TRACKP (closed-loop lane): reactive price-aware advance selling.
v50 fork economy: EGG (no-YARN) | SHEEP (YARN), forked at day 6 on
unlocked_shops, our own reactive sell layer on top. Standalone, stdlib only."""
import base64, gzip, json, os

_EGG  = json.loads(gzip.decompress(base64.b64decode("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")).decode())
_YARN = json.loads(gzip.decompress(base64.b64decode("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")).decode())

# our own sell economy (the tunable, non-flooding part)
LATE_MULT = float(os.environ.get("KAGG_LATEMULT", "0.5"))
EARLY_DAYS = int(os.environ.get("KAGG_EARLYDAYS", "12"))
FINAL_DUMP = int(os.environ.get("KAGG_FINALDUMP", "700"))
MARKET_CAP = 10
SELL_PRIORITY = ["MELON", "STRAWBERRY", "MILK", "WOOL", "EGG", "CARROT", "TOMATO"]
ALLP = ["WHEAT","CARROT","TOMATO","STRAWBERRY","MELON","EGG","MILK","WOOL","FERTILIZER"]
SELL_CAP = {"MELON":6,"STRAWBERRY":8,"MILK":7,"WOOL":6,"EGG":20,"CARROT":14,"TOMATO":12}
if os.environ.get("KAGG_SELLCAP"):
    SELL_CAP.update(json.loads(os.environ["KAGG_SELLCAP"]))
_S = {}



# ---- v18 overlay: v49-style price-impact SELL ranking ----------------------
_ABOVE = {
    "WHEAT": (25, 400, "log", 0.20), "CARROT": (35, 450, "sqrt", 0.70),
    "TOMATO": (60, 200, "sqrt", 0.60), "STRAWBERRY": (120, 100, "linear", 1.60),
    "MELON": (250, 300, "sq", 3.60), "EGG": (50, 332, "log", 0.20),
    "MILK": (160, 122, "linear", 1.60), "WOOL": (200, 105, "sq", 3.20),
    "FERTILIZER": (100, 200, "linear", 0.40),
}
_I0 = 10000


def _shape(fn, x):
    import math
    x = max(0.0, float(x))
    if fn == "linear":
        return x
    if fn == "sq":
        return x * x
    if fn == "sqrt":
        return math.sqrt(x)
    if fn == "log":
        return math.log(1.0 + x)
    return x


def _quote(item, surplus):
    base, T, fn, target = _ABOVE[item]
    amp = target * base / _shape(fn, T)
    return max(1, int(round(base - amp * _shape(fn, surplus))))


def _rank_sells(obs, sells):
    """Reorder planned SELLs by self price impact. V18_RANK: 1 desc all,
    2 asc all, 3 desc excl WHEAT/FERTILIZER, 4 desc top-4 fragile."""
    mode = os.environ.get("V18_RANK", "1")
    if not mode or mode == "0" or len(sells) < 2:
        return sells
    inv = (obs.get("market") or {}).get("inventory") or {}
    top4 = ("MELON", "STRAWBERRY", "MILK", "WOOL")
    scored = []
    for i, o in enumerate(sells):
        item, qty = o[1], max(0, int(o[2]))
        s = max(0.0, float(inv.get(item, _I0)) - _I0)
        impact = qty * (_quote(item, s) - _quote(item, s + qty))
        if mode == "3" and item in ("WHEAT", "FERTILIZER"):
            impact = -1.0
        if mode == "4" and item not in top4:
            impact = -1.0
        scored.append((-impact, i, o))
    if mode == "2":
        scored.sort(key=lambda t: (-t[0], t[1]))
    else:
        scored.sort(key=lambda t: (t[0], t[1]))
    return [t[2] for t in scored]


def _sells(obs, buys_used, tape):
    slots = MARKET_CAP - buys_used
    if slots <= 0:
        return []
    shed = (obs.get("private") or {}).get("shed", {}) or {}
    step = int(obs.get("step", 0) or 0)
    out = []
    if step >= FINAL_DUMP:
        for p in ALLP:
            if len(out) >= slots: break
            if shed.get(p,0) > 0: out.append(["SELL", p, 1000])
        return _rank_sells(obs, out)
    # The embedded tape carries its own (proven) revenue sell schedule; adding
    # aggressive reactive sells ON TOP over-sold and self-crashed the fragile
    # markets (-4608). Instead only SWEEP product the tape stranded above a
    # safety threshold, so we never crash a market the tape was pacing.
    SWEEP = int(os.environ.get("KAGG_SWEEP", "40"))
    for p in SELL_PRIORITY:
        if len(out) >= slots: break
        have = shed.get(p, 0)
        if have >= SWEEP:
            out.append(["SELL", p, have - 8])
    # CLOSED-LOOP one-turn FRONT-RUN (quantity-CONSERVED). The reactive-router
    # lineage (aurax7/yhay81) wins by "bringing planned sales forward one turn"
    # to sell into the shared market before the rival crashes the price. We
    # answer symmetrically: pull the TAPE'S OWN next-turn fragile SELLs forward
    # one turn. Conserved via a ledger that agent() honours when that future
    # step arrives (subtracting the pulled qty), so total volume is UNCHANGED --
    # no fresh sells, no self-crash (the earlier "add sells into price strength"
    # over-sold: -774 vs -262 for pure tape). This is the closed loop: read our
    # own schedule + live shed, shift timing, conserve quantity.
    FR_ON = os.environ.get("KAGG_FRONTRUN", "1") != "0"
    FR_FROM = int(os.environ.get("KAGG_FRFROM", "145"))
    FR_LOOK = int(os.environ.get("KAGG_FRLOOK", "1"))
    _frg = int(os.environ.get("V18_FRGATE", "0") or "0")
    if _frg == 1:
        FR_ON = FR_ON and step % 4 == 0
    elif _frg == 2:
        _sh = (obs.get("town") or {}).get("unlocked_shops", []) or []
        FR_ON = FR_ON and step % 4 == 0 and bool(_sh)
    if FR_ON and step >= FR_FROM and tape:
        ledger = _S.setdefault("pulled", {})
        already = set(o[1] for o in out if isinstance(o, list) and len(o) >= 2)
        for t in range(step + 1, min(step + 1 + FR_LOOK, len(tape))):
            for o in (tape[t].get("market") or []):
                if len(out) >= slots:
                    break
                if not (isinstance(o, list) and len(o) >= 3 and o[0] == "SELL"):
                    continue
                p = o[1]
                if p in ("WHEAT", "FERTILIZER") or p in already:
                    continue                      # feed-critical / already selling
                pulled_prev = ledger.get(t, {}).get(p, 0)
                q = min(int(o[2] or 0) - pulled_prev, int(shed.get(p, 0) or 0))
                if q < 1:
                    continue
                out.append(["SELL", p, q]); already.add(p)
                ledger.setdefault(t, {})[p] = pulled_prev + q
    # v17 graft: gated 3-step MILK advance (cycle phase gate), conserved via
    # the same pulled ledger. V18_MILK3=1.
    if (os.environ.get("V18_MILK3") == "1" and tape and step >= 260
            and step < 640 and step % 4 == 0 and len(out) < slots):
        ledger = _S.setdefault("pulled", {})
        already = set(o[1] for o in out if isinstance(o, list) and len(o) >= 2)
        if "MILK" not in already:
            for t in range(step + 1, min(step + 4, len(tape))):
                hit = None
                for o in (tape[t].get("market") or []):
                    if (isinstance(o, list) and len(o) >= 3 and o[0] == "SELL"
                            and o[1] == "MILK" and 1 <= int(o[2]) <= 9):
                        hit = o
                        break
                if hit is None:
                    continue
                pulled_prev = ledger.get(t, {}).get("MILK", 0)
                q = min(int(hit[2] or 0) - pulled_prev, int(shed.get("MILK", 0) or 0))
                if q >= 1:
                    out.append(["SELL", "MILK", q])
                    ledger.setdefault(t, {})["MILK"] = pulled_prev + q
                break
    return _rank_sells(obs, out)


def agent(obs):
    try:
        return _agent(obs)
    except Exception:
        return {"farmer": ["PASS"], "hands": [], "market": []}


def _agent(obs):
    step = int(obs.get("step", 0) or 0)
    if step == 0: _S.clear()
    shops = (obs.get("town") or {}).get("unlocked_shops", []) or []
    # day-6 fork: commit once shops known (openings identical pre-145 so safe early)
    if "fork" not in _S and (step >= 145 or "YARN_STORE" in shops):
        _S["fork"] = "YARN" if "YARN_STORE" in shops else "EGG"
    tape = _YARN if _S.get("fork") == "YARN" else _EGG
    if step < len(tape):
        base = tape[step]
        farmer = list(base.get("farmer",["PASS"]))
        hands = [list(h) for h in base.get("hands",[])]
        buys = [list(m) for m in base.get("market",[])]
        # honour front-run pulls: subtract this step's SELLs already pulled
        # forward on an earlier turn, so total sell volume is conserved.
        pulled = _S.get("pulled", {}).pop(step, None)
        if pulled:
            adj = []
            for o in buys:
                if (isinstance(o, list) and len(o) >= 3 and o[0] == "SELL"
                        and o[1] in pulled and pulled[o[1]] > 0):
                    take = min(int(o[2] or 0), pulled[o[1]])
                    pulled[o[1]] -= take
                    left = int(o[2] or 0) - take
                    if left > 0:
                        adj.append([o[0], o[1], left])
                else:
                    adj.append(o)
            buys = adj
        buys = buys[:MARKET_CAP]
    else:
        farmer, hands, buys = ["PASS"], [], []
    market = (_sells(obs, len(buys), tape) + buys)[:MARKET_CAP]
    return {"farmer": farmer, "hands": hands, "market": market}
