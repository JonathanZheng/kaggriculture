"""Analyse our ladder games: signatures, family classification, fertilizer race.

Usage:
    python3 agent/analyze_v10_losses.py                # all games in replay/
    python3 agent/analyze_v10_losses.py <episode_id>   # one game, deep (fert trace)

Prints per game: banks, margin, W/L, sell fingerprint, herd, hires, farm actions,
and (deep mode) the fertilizer cumulative-sold race by day + per-item revenue
attribution for both seats.

Opponent families are keyed by the sell fingerprint (FERT/WHEAT/MILK/STRAW/WOOL/MELON
top-6); the classifier maps to the families observed in the Aug-17..20 meta
(see docs/2026-08-20-meta-shift-v10-loss-analysis.md).
"""
import json
import sys
from collections import Counter
from pathlib import Path

REPLAY = Path(__file__).parent.parent / "replay"
OURS = "Jonathan Zheng"
PREMIUM = {"MELON", "MILK", "STRAWBERRY", "WOOL"}

FAMILIES = {
    "new-3Q(2932fert)": ((2932, 856, 279, 274, 120, 72), 350),
    "E279(ours)": ((1906, 1138, 320, 254, 150, 120), 120),
    "kawashigi-C6S8": ((1735, 1465, 189, 255, 271, 120), 120),
    "C8S4-elzandi": ((300, 479, 320, 300, 154, 126), 90),
    "C9S4-farmville": ((235, 455, 241, 286, 132, 114), 90),
}


def classify(sells):
    vec = tuple(sells.get(i, 0) for i in ("FERTILIZER", "WHEAT", "MILK",
                                          "STRAWBERRY", "WOOL", "MELON"))
    best, best_d = "?", 10 ** 9
    for name, (proto, tol) in FAMILIES.items():
        d = sum(abs(a - b) for a, b in zip(vec, proto))
        if d < best_d:
            best, best_d = name, d
    return best if best_d < 1200 else f"other({best_d})"


def signature(replay, seat):
    steps = replay.get("steps", [])
    sells = Counter()
    sell_orders = Counter()
    buys = Counter()
    hires = 0
    farm = Counter()
    for t, state in enumerate(steps):
        if not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        action = entry.get("action", {}) or {}
        for o in action.get("market", []) or []:
            if not o:
                continue
            kind = o[0]
            if kind == "HIRE":
                hires += 1
                continue
            if len(o) < 2:
                continue
            if kind == "SELL":
                try:
                    sells[o[1]] += int(o[2])
                    sell_orders[o[1]] += 1
                except (TypeError, ValueError):
                    pass
            elif kind == "BUY_PRODUCT":
                try:
                    buys[o[1]] += int(o[2])
                except (TypeError, ValueError):
                    pass
        for key in ("farmer", "hands"):
            for a in action.get(key, []) or []:
                if isinstance(a, list) and a:
                    farm[a[0]] += 1
    obs = steps[-1][seat].get("observation", {}) or {}
    cows = sheep = 0
    farms = obs.get("farms", []) or []
    if seat < len(farms):
        for row in farms[seat].get("tiles", []) or []:
            for tile in row if isinstance(row, list) else [row]:
                if isinstance(tile, dict):
                    a = tile.get("animal")
                    cows += int(a == "COW")
                    sheep += int(a == "SHEEP")
    return {"sells": dict(sells), "buys": dict(buys), "hires": hires,
            "farm": dict(farm), "cows": cows, "sheep": sheep,
            "bank": (steps[-1][seat].get("reward") if steps else 0)}


def fmt(s, name=""):
    units = {k: v for k, v in sorted(s["sells"].items(), key=lambda kv: -kv[1])}
    top = "/".join(f"{k}:{v}" for k, v in list(units.items())[:6])
    fam = classify(s["sells"])
    fert_c = s["farm"].get("COLLECT_FERTILIZER", 0)
    return (f"{name:<20} C{s['cows']}S{s['sheep']} b {s['bank']:>7,.0f} "
            f"fertC {fert_c:>3} hires {s['hires']:>3} [{fam}] {top}")


def fert_race(replay, seat):
    steps = replay.get("steps", [])
    cum = {}
    for t, state in enumerate(steps):
        if not state or seat >= len(state):
            continue
        action = state[seat].get("action", {}) or {}
        for o in action.get("market", []) or []:
            if len(o) >= 3 and o[0] == "SELL" and o[1] == "FERTILIZER":
                cum[t] = cum.get(t, 0) + int(o[2])
    days = {}
    tot = 0
    for t in sorted(cum):
        tot += cum[t]
        days[t // 24] = tot
    return days, tot


def attribution(replay, seat):
    """Rough per-item revenue (qty × price at order time) for both seats."""
    steps = replay["steps"]
    rev = Counter()
    prices = {}
    for t, state in enumerate(steps):
        if not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        obs = entry.get("observation", {}) or {}
        prices = dict((obs.get("market") or {}).get("prices") or {})
        for o in (entry.get("action", {}) or {}).get("market", []) or []:
            if len(o) >= 3 and o[0] == "SELL":
                try:
                    rev[o[1]] += int(o[2]) * float(prices.get(o[1], 0) or 0)
                except (TypeError, ValueError):
                    pass
    return dict(rev)


def one(ep):
    p = REPLAY / f"{ep}.json"
    if not p.exists():
        print(f"{ep}: not cached (pull with kaggle competitions replay {ep})")
        return
    r = json.loads(p.read_text())
    names = (r.get("info") or {}).get("TeamNames", [])
    if len(names) < 2:
        return
    seat = next((i for i, n in enumerate(names) if OURS in n), 0)
    us, op = signature(r, seat), signature(r, 1 - seat)
    margin = us["bank"] - op["bank"]
    print(f"ep {ep} {names[1-seat][:24]:<26} ver {r.get('module_version','?'):<8} "
          f"m {margin:+,.0f} {'W' if margin > 0 else 'L'}")
    print("  " + fmt(us, "US"))
    print("  " + fmt(op, "OPP"))
    if "--deep" in sys.argv:
        d0, t0 = fert_race(r, seat)
        d1, t1 = fert_race(r, 1 - seat)
        print(f"  fert race: us {t0} vs opp {t1}  (by day: "
              + " ".join(f"d{d}:{d0.get(d,0)}/{d1.get(d,0)}"
                         for d in sorted(set(d0) | set(d1)) if d % 2 == 0))
        rv0, rv1 = attribution(r, seat), attribution(r, 1 - seat)
        top0 = sorted(rv0.items(), key=lambda kv: -kv[1])[:6]
        top1 = sorted(rv1.items(), key=lambda kv: -kv[1])[:6]
        print("  rev us: " + "  ".join(f"{k} {v:,.0f}" for k, v in top0))
        print("  rev op: " + "  ".join(f"{k} {v:,.0f}" for k, v in top1))


def all_games():
    games = []
    for p in sorted(REPLAY.glob("*.json")):
        if not p.stem.isdigit():
            continue
        try:
            r = json.loads(p.read_text())
        except Exception:  # noqa: BLE001
            continue
        if len(r.get("steps", [])) < 719:
            continue
        names = (r.get("info") or {}).get("TeamNames", [])
        if len(names) < 2 or not any(OURS in n for n in names):
            continue
        seat = next(i for i, n in enumerate(names) if OURS in n)
        games.append((p.stem, r, seat))
    games.sort(key=lambda g: -int(g[0]))
    wins = losses = 0
    margins = []
    by_family = Counter()
    for ep, r, seat in games:
        us, op = signature(r, seat), signature(r, 1 - seat)
        m = us["bank"] - op["bank"]
        margins.append(m)
        wins += int(m > 0)
        losses += int(m < 0)
        by_family[(classify(op["sells"]), "W" if m > 0 else "L")] += 1
        print(f"ep {ep} {r.get('info',{}).get('TeamNames',['?','?'])[1-seat][:22]:<24} "
              f"m {m:+,.0f} {'W' if m > 0 else 'L'}")
    print(f"\n{len(games)} games: {wins}W-{losses}L  mean margin "
          f"{sum(margins)/len(margins):+,.0f}")
    print("by (opponent family, result):")
    for (fam, res), n in sorted(by_family.items()):
        print(f"  {fam:<22} {res}: {n}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        for ep in args:
            one(ep)
    else:
        all_games()


if __name__ == "__main__":
    main()
