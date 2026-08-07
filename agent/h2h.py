"""Head-to-head: our route agent vs the decoded top-meta notebook agents.

Protocol: fixed seed set, seat-swapped pairs, 1.32.4 engine (the notebooks'
target engine). Report win rate, mean margin, worst margin per matchup.
"""
import importlib.util
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from route_lib import RouteAgent
from screen import run_game

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401, 90263313, 90263291,
         90260417, 90253274, 90241988, 90239821]


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    opponents_dir = pathlib.Path(__file__).parent / "opponents"
    route_file = pathlib.Path(__file__).parent / "routes" / "best_route.json"
    route = json.loads(route_file.read_text())

    opponents = {}
    for p in sorted(opponents_dir.glob("*_main.py")):
        name = p.name.replace("_main.py", "")
        try:
            mod = load_module(p, f"opp_{name}")
            if callable(getattr(mod, "agent", None)):
                opponents[name] = mod.agent
                print(f"loaded opponent: {name} (agent callable)")
        except Exception as e:
            print(f"FAILED {name}: {e}")

    # sanity: each opponent can run one turn
    sample_obs = {"step": 0, "player": 0, "day": 0, "hour": 0,
                  "farms": [{"tiles": [[None]*10 for _ in range(10)], "farmer": [4, 4], "hands": [], "money": 3000, "unlocked_quadrants": ["NW"]}],
                  "market": {"inventory": {}, "prices": {}}, "private": {"shed": {}, "seeds": {}, "inventories": [{}]}}
    for name, fn in opponents.items():
        try:
            a = fn(sample_obs)
            assert isinstance(a, dict) and "farmer" in a
            print(f"  {name}: one-turn OK -> {list(a.keys())}")
        except Exception as e:
            print(f"  {name}: one-turn FAIL {e}")

    our = RouteAgent(route["tape"], impact=True)
    results = {}
    for name, opp in opponents.items():
        rows = []
        for seed in SEEDS:
            try:
                bank, status = run_game(our, opp, seed)
                if status[0] == "DONE" and status[1] == "DONE":
                    rows.append({"seat": 0, "win": bank[0] > bank[1], "margin": bank[0] - bank[1]})
                else:
                    rows.append({"seat": 0, "win": False, "margin": -10**9, "error": status})
            except Exception as e:
                rows.append({"seat": 0, "win": False, "margin": -10**9, "error": str(e)})
            try:
                bank, status = run_game(opp, our, seed)
                if status[0] == "DONE" and status[1] == "DONE":
                    rows.append({"seat": 1, "win": bank[1] > bank[0], "margin": bank[1] - bank[0]})
                else:
                    rows.append({"seat": 1, "win": False, "margin": -10**9, "error": status})
            except Exception as e:
                rows.append({"seat": 1, "win": False, "margin": -10**9, "error": str(e)})
        wins = sum(1 for r in rows if r.get("win"))
        margins = [r["margin"] for r in rows if r.get("margin") != -10**9]
        results[name] = {
            "games": len(rows),
            "wins": wins,
            "losses": len(rows) - wins,
            "win_rate": wins / len(rows),
            "mean_margin": sum(margins) / len(margins) if margins else None,
            "worst_margin": min(margins) if margins else None,
            "errors": sum(1 for r in rows if r.get("error")),
        }
        r = results[name]
        print(f"vs {name:14} {r['wins']:2}-{r['losses']:2} ({r['win_rate']:.1%}) "
              f"mean {r['mean_margin']:+,.0f} worst {r['worst_margin']:+,.0f} errors {r['errors']}")

    # impact-layer ablation vs the strongest opponent
    print("\nimpact ablation (vs all opponents):")
    for impact in (False, True):
        agent = RouteAgent(route["tape"], impact=impact)
        tot_w, tot_g, tot_m = 0, 0, []
        for name, opp in opponents.items():
            for seed in SEEDS:
                try:
                    bank, status = run_game(agent, opp, seed)
                    if status[0] == "DONE" and status[1] == "DONE":
                        tot_g += 1
                        tot_w += bank[0] > bank[1]
                        tot_m.append(bank[0] - bank[1])
                except Exception:
                    pass
                try:
                    bank, status = run_game(opp, agent, seed)
                    if status[0] == "DONE" and status[1] == "DONE":
                        tot_g += 1
                        tot_w += bank[1] > bank[0]
                        tot_m.append(bank[1] - bank[0])
                except Exception:
                    pass
        print(f"  impact={impact}: {tot_w}/{tot_g} ({tot_w/tot_g:.1%}) mean_margin {sum(tot_m)/len(tot_m):+,.0f}")

    out = pathlib.Path(__file__).parent / "routes" / "head2head.json"
    out.write_text(json.dumps(results, indent=1))
    print(f"\nsaved: {out}")


if __name__ == "__main__":
    main()
