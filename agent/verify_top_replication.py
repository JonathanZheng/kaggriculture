"""Verify the hybrid replication against the #1 player's actual recent games
vs 5 unique opponents.

For each game: replay the opponent's recorded tape against OUR hybrid on the
exact game seed, then compare (a) our final bank vs kawashigi's actual bank,
(b) kawashigi's actual action histogram vs the tape's histogram. If the
replication is accurate, the op histograms match and the banks track.
"""
import json
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from collections import Counter

from candidate_top_tape import _TAPE

GAMES = [
    ("93186740", "Emile Andrieu"),
    ("93167912", "uri_kkyhr"),
    ("93149711", "Mohamed abdelrazik"),
    ("93141393", "Jeki Wan Taufik"),
    ("93133795", "Utkarsh #2"),
]


def tape_ops():
    ops = Counter()
    for act in _TAPE:
        for ua in [act.get("farmer")] + list(act.get("hands", [])):
            if ua:
                ops[ua[0]] += 1
        for o in act.get("market", []):
            if o:
                ops["MKT:" + o[0]] += 1
    return ops


def _opp_tape(raw, opp_seat):
    steps = raw["steps"]
    return [steps[i + 1][opp_seat]["action"] for i in range(len(steps) - 1)]


def _game(task):
    from candidate_top_tape import TopTapeAgent
    from screen import run_game

    ep, opp_name = task
    raw = json.load(open(f"replay/{ep}.json"))
    info = raw.get("info") or {}
    names = info.get("TeamNames") or []
    seed = info.get("seed")
    kawashigi_seat = names.index("\u30ab\u30ef\u30b7\u30ae")
    opp_seat = 1 - kawashigi_seat
    his_bank = raw["rewards"][kawashigi_seat]

    his_ops = Counter()
    for st in raw["steps"]:
        rec = st[kawashigi_seat]
        a = rec["action"]
        for ua in [a.get("farmer")] + list(a.get("hands", [])):
            if ua:
                his_ops[ua[0]] += 1
        for o in a.get("market", []):
            if o:
                his_ops["MKT:" + o[0]] += 1

    opp = _opp_tape(raw, opp_seat)
    hybrid = TopTapeAgent(_TAPE)
    opp_iter = iter(opp)

    def opp_agent(obs):
        return next(opp_iter, {"farmer": ["PASS"], "hands": [], "market": []})

    if kawashigi_seat == 0:
        bank, status = run_game(hybrid, opp_agent, seed)
        our_bank = bank[0]
    else:
        bank, status = run_game(opp_agent, hybrid, seed)
        our_bank = bank[1]
    ok = status[0] == "DONE" and status[1] == "DONE"

    t = tape_ops()
    diff_ops = {k: (his_ops.get(k, 0), t.get(k, 0)) for k in set(his_ops) | set(t)
                if his_ops.get(k, 0) != t.get(k, 0)}
    return {"ep": ep, "opp": opp_name, "ok": ok, "seed": seed,
            "his_bank": his_bank, "our_bank": our_bank,
            "his_ops_total": sum(his_ops.values()), "tape_ops_total": sum(t.values()),
            "op_diffs": diff_ops}


def main():
    with mp.Pool(min(5, mp.cpu_count())) as pool:
        results = pool.map(_game, GAMES)
    for r in results:
        print(f"ep {r['ep']} vs {r['opp']:18s} seed {r['seed']}: "
              f"kawashigi {r['his_bank']:>9,.0f}  us {r['our_bank']:>9,.0f}  "
              f"diff {r['our_bank'] - r['his_bank']:+,.0f}  ok={r['ok']}")
        if r["op_diffs"]:
            print("   op diffs (his vs tape):", r["op_diffs"])
        else:
            print("   ops: IDENTICAL to the tape")
    ok = all(r["ok"] for r in results)
    print("all DONE:", ok)


if __name__ == "__main__":
    main()
