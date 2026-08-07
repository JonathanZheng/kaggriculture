"""Live round-robin: every decoded route (wrapped with OUR RouteAgent upgrades)
vs every decoded opponent agent, fixed seeds, both seats."""
import importlib.util
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from route_lib import RouteAgent
from screen import run_game

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401]


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def get_tape(module):
    """The notebooks store their 719-step tape in module._ACTIONS."""
    for attr in ("_ACTIONS", "ACTIONS"):
        v = getattr(module, attr, None)
        if isinstance(v, list) and v and isinstance(v[0], dict):
            return v
    return None


def main():
    opponents_dir = pathlib.Path(__file__).parent / "opponents"
    # load opponent agents
    opponents = {}
    for p in sorted(opponents_dir.glob("*_main.py")):
        name = p.name.replace("_main.py", "")
        try:
            mod = load_module(p, f"opp_{name}")
            if callable(getattr(mod, "agent", None)):
                tape = get_tape(mod)
                opponents[name] = {"agent": mod.agent, "module": mod, "tape": tape}
                print(f"opponent {name}: agent OK, tape {'OK' if tape else 'MISSING'}")
        except Exception as e:
            print(f"FAILED {name}: {e}")

    # our candidate tapes from screening
    route_file = pathlib.Path(__file__).parent / "routes" / "best_route.json"
    best = json.loads(route_file.read_text())
    routes = {"ours_55281029": best["tape"]}
    for name, opp in opponents.items():
        if opp["tape"] is not None:
            routes[f"route_{name}"] = opp["tape"]

    print("\nroutes:", list(routes.keys()), "\n")

    results = {}
    for rname, tape in routes.items():
        wrapped = RouteAgent(tape, impact=True)
        rows = []
        for oname, opp in opponents.items():
            for seed in SEEDS:
                try:
                    bank, status = run_game(wrapped, opp["agent"], seed)
                    if status[0] == "DONE" and status[1] == "DONE":
                        rows.append({"opp": oname, "seat": 0, "win": bank[0] > bank[1],
                                     "margin": bank[0] - bank[1], "us": bank[0], "them": bank[1]})
                    else:
                        rows.append({"opp": oname, "seat": 0, "win": False, "margin": -10**9,
                                     "us": 0, "them": 0, "error": status})
                except Exception as e:
                    rows.append({"opp": oname, "seat": 0, "win": False, "margin": -10**9,
                                 "us": 0, "them": 0, "error": str(e)})
                try:
                    bank, status = run_game(opp["agent"], wrapped, seed)
                    if status[0] == "DONE" and status[1] == "DONE":
                        rows.append({"opp": oname, "seat": 1, "win": bank[1] > bank[0],
                                     "margin": bank[1] - bank[0], "us": bank[1], "them": bank[0]})
                    else:
                        rows.append({"opp": oname, "seat": 1, "win": False, "margin": -10**9,
                                     "us": 0, "them": 0, "error": status})
                except Exception as e:
                    rows.append({"opp": oname, "seat": 1, "win": False, "margin": -10**9,
                                 "us": 0, "them": 0, "error": str(e)})
        wins = sum(1 for r in rows if r.get("win"))
        margins = [r["margin"] for r in rows if r.get("margin") != -10**9]
        results[rname] = {
            "games": len(rows), "wins": wins, "losses": len(rows) - wins,
            "win_rate": wins / len(rows),
            "mean_margin": sum(margins) / len(margins) if margins else None,
            "mean_us_bank": sum(r["us"] for r in rows if r["us"]) / sum(1 for r in rows if r["us"]),
        }
        r = results[rname]
        print(f"{rname:18} {r['wins']:3}-{r['losses']:3} ({r['win_rate']:.1%}) "
              f"mean_margin {r['mean_margin']:+,.0f} mean_our_bank {r['mean_us_bank']:,.0f}")

    out = pathlib.Path(__file__).parent / "routes" / "roundrobin.json"
    out.write_text(json.dumps(results, indent=1))
    print(f"\nsaved: {out}")


if __name__ == "__main__":
    main()
