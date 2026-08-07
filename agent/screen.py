"""Extract candidate routes from top public replays and screen them strict-future.

Protocol (mirrors the top-meta notebooks):
- Candidates: for each of the top teams by rating, the episode where their seat
  reached its highest rating; tape = that seat's recorded 719 actions.
- Cases: strong recent public episodes (both seats replayed verbatim), split by
  creation time so nothing created before the candidate's own episode is used to
  judge it (strict-future bias control where data allows).
- Score per case: win/loss + bank margin from the candidate's seat, both seats.
"""
import json
import os
import sys
import time
import traceback
from pathlib import Path

import pyarrow.parquet as pq

DATA = Path(os.environ.get("EPISODES_DIR", "kaggriculture-data/episodes"))
sys.path.insert(0, str(Path(__file__).parent))
from route_lib import RouteAgent, ReplayAgent, extract_tape


def load_episodes():
    import pandas as pd
    return pd.read_csv(DATA / "episodes.csv")


def load_replays(need_ids):
    """Load only the replay rows we need."""
    need = set(need_ids)
    out = {}
    pf = pq.ParquetFile(DATA / "replays.parquet")
    for rg in range(pf.num_row_groups):
        batch = pf.read_row_group(rg)
        ids = batch.column("episode_id").to_pylist()
        jsons = batch.column("replay_json").to_pylist()
        for eid, rj in zip(ids, jsons):
            if eid in need:
                out[eid] = json.loads(rj)
        if len(out) >= len(need):
            break
    return out


def pick_candidates(ep, replays, top_teams=8):
    """One route per top team, preferring the team's OLDEST strong episode
    (route donor before the strict-future window)."""
    pub = ep[ep["type"] == "EPISODE_TYPE_PUBLIC"].copy()
    pub["maxr"] = pub[["rating_0", "rating_1"]].max(axis=1)
    pub = pub[pub["episode_id"].isin(replays.keys())]
    rows = []
    for _, r in pub.sort_values("maxr", ascending=False).iterrows():
        sub = str(r["sub_0"]) if r["rating_0"] >= r["rating_1"] else str(r["sub_1"])
        seat = 0 if r["rating_0"] >= r["rating_1"] else 1
        rows.append((r["episode_id"], sub, seat, r["maxr"], r["create_time"]))
    # per-submission: take the OLDEST episode among its strong games
    per_sub = {}
    for eid, sub, seat, rating, created in sorted(rows, key=lambda t: t[4]):
        if sub not in per_sub:
            per_sub[sub] = {"episode_id": eid, "seat": seat, "rating": rating, "created": created}
    # keep the strongest submissions
    ranked = sorted(per_sub.items(), key=lambda kv: -kv[1]["rating"])[:top_teams]
    candidates = []
    for sub, meta in ranked:
        replay = replays.get(meta["episode_id"])
        if not replay:
            continue
        steps = replay.get("steps", [])
        if len(steps) < 719:
            continue
        tape = extract_tape(steps, meta["seat"])
        if not tape:
            continue
        candidates.append({
            "submission": sub,
            "episode_id": meta["episode_id"],
            "seat": meta["seat"],
            "rating": meta["rating"],
            "created": meta["created"],
            "seed": (replay.get("info") or {}).get("seed"),
            "tape": tape,
        })
    return candidates


def pick_cases(ep, replays, min_rating=2880.0, max_cases=40):
    """Newest strong public episodes as strict-future cases (both seats)."""
    pub = ep[ep["type"] == "EPISODE_TYPE_PUBLIC"].copy()
    pub["maxr"] = pub[["rating_0", "rating_1"]].max(axis=1)
    pub = pub[(pub["maxr"] >= min_rating) & (pub["episode_id"].isin(replays.keys()))]
    pub = pub.sort_values("create_time", ascending=False)
    cases = []
    for _, r in pub.head(max_cases // 2).iterrows():
        replay = replays.get(r["episode_id"])
        if not replay or len(replay.get("steps", [])) < 719:
            continue
        seed = (replay.get("info") or {}).get("seed")
        tapes = [extract_tape(replay["steps"], 0), extract_tape(replay["steps"], 1)]
        if not tapes[0] or not tapes[1]:
            continue
        cases.append({
            "episode_id": r["episode_id"],
            "created": r["create_time"],
            "seed": seed,
            "tapes": tapes,
            "ratings": (r["rating_0"], r["rating_1"]),
        })
    return cases


def run_game(agent_a, agent_b, seed, episode_steps=720):
    from kaggle_environments import make
    env = make("kaggriculture", configuration={
        "episodeSteps": episode_steps,
        "seed": seed,
    }, debug=False)
    # kaggle-environments requires functions/lambdas; plain callable instances ERROR.
    env.run([lambda obs: agent_a(obs), lambda obs: agent_b(obs)])
    final = env.steps[-1]
    bank = [s.reward or 0 for s in final]
    status = [s.status for s in final]
    return bank, status


def screen(candidate, cases, impact=True, strict_future=True):
    agent = RouteAgent(candidate["tape"], impact=impact)
    results = []
    for case in cases:
        # strict-future: only cases created after the candidate's own episode
        if strict_future and case["created"] <= candidate["created"]:
            continue
        opp_seat_0 = ReplayAgent(case["tapes"][1])
        opp_seat_1 = ReplayAgent(case["tapes"][0])
        # candidate on seat 0
        try:
            bank, status = run_game(agent, opp_seat_0, case["seed"])
            if status[0] == "DONE":
                results.append({"seat": 0, "win": bank[0] > bank[1], "tie": bank[0] == bank[1],
                                "margin": bank[0] - bank[1], "bank": bank[0],
                                "opponent_rating": case["ratings"][1]})
        except Exception:
            results.append({"seat": 0, "win": False, "tie": False, "margin": -10**9,
                            "bank": 0, "opponent_rating": case["ratings"][1], "error": True})
        # candidate on seat 1
        try:
            bank, status = run_game(opp_seat_1, agent, case["seed"])
            if status[1] == "DONE":
                results.append({"seat": 1, "win": bank[1] > bank[0], "tie": bank[1] == bank[0],
                                "margin": bank[1] - bank[0], "bank": bank[1],
                                "opponent_rating": case["ratings"][0]})
        except Exception:
            results.append({"seat": 1, "win": False, "tie": False, "margin": -10**9,
                            "bank": 0, "opponent_rating": case["ratings"][0], "error": True})
    return results


def summarize(name, results):
    wins = sum(1 for r in results if r.get("win"))
    ties = sum(1 for r in results if r.get("tie"))
    games = len(results)
    margins = [r["margin"] for r in results if r.get("margin") != -10**9]
    mean_m = sum(margins) / len(margins) if margins else 0
    worst = min(margins) if margins else 0
    errors = sum(1 for r in results if r.get("error"))
    return {
        "candidate": name,
        "games": games,
        "wins": wins,
        "losses": games - wins - ties,
        "win_rate": wins / games if games else 0,
        "mean_margin": mean_m,
        "worst_margin": worst,
        "errors": errors,
    }


def main():
    ep = load_episodes()
    pub = ep[ep["type"] == "EPISODE_TYPE_PUBLIC"]
    pub = pub.copy()
    pub["maxr"] = pub[["rating_0", "rating_1"]].max(axis=1)
    strong = pub[pub["maxr"] >= 2880.0]
    need_ids = set(strong["episode_id"].astype(int).tolist())
    print(f"loading replays for {len(need_ids)} episodes...")
    replays = load_replays(need_ids)
    print(f"loaded {len(replays)} replays")

    candidates = pick_candidates(ep, replays, top_teams=8)
    print(f"candidates: {len(candidates)}")
    for c in candidates:
        print(f"  sub {c['submission']} ep {c['episode_id']} seat {c['seat']} rating {c['rating']:.0f}")

    cases = pick_cases(ep, replays, min_rating=2880.0, max_cases=60)
    print(f"cases: {len(cases)} episodes ({len(cases)*2} seat-games)")

    summary = []
    for c in candidates:
        t0 = time.time()
        results = screen(c, cases, impact=True, strict_future=False)  # rank on all cases
        s = summarize(c["submission"], results)
        s["rating"] = c["rating"]
        s["episode"] = c["episode_id"]
        s["seconds"] = round(time.time() - t0)
        summary.append(s)
        print(f"  {s['candidate']}: {s['wins']}-{s['losses']}-{s['games']-s['wins']-s['losses']} "
              f"({s['win_rate']:.1%}) mean_margin {s['mean_margin']:+,.0f} worst {s['worst_margin']:+,.0f} "
              f"errors {s['errors']} [{s['seconds']}s]")

    summary.sort(key=lambda s: (-s["win_rate"], -s["mean_margin"]))
    print("\nRANKING (all cases):")
    for i, s in enumerate(summary):
        print(f"  #{i+1} sub {s['candidate']} (rating {s['rating']:.0f}): "
              f"{s['wins']}-{s['losses']} {s['win_rate']:.1%} mean_margin {s['mean_margin']:+,.0f}")

    best = summary[0]
    best_c = next(c for c in candidates if c["submission"] == best["candidate"])
    out_dir = Path(__file__).parent / "routes"
    out_dir.mkdir(exist_ok=True)
    with open(out_dir / "best_route.json", "w") as f:
        json.dump({"submission": best_c["submission"], "episode_id": best_c["episode_id"],
                   "seat": best_c["seat"], "seed": best_c["seed"], "tape": best_c["tape"]}, f)
    print(f"\nbest route saved: {out_dir / 'best_route.json'}")
    with open(out_dir / "screen_summary.json", "w") as f:
        json.dump(summary, f, indent=1)

    # Impact-layer ablation on the strict-future slice (newest 12 episodes)
    print("\nIMPACT ABLATION (strict-future, newest cases):")
    cases_sf = pick_cases(ep, replays, min_rating=2880.0, max_cases=24)
    for impact in (False, True):
        results = screen(best_c, cases_sf, impact=impact, strict_future=True)
        s = summarize(f"impact={impact}", results)
        print(f"  impact={impact}: {s['wins']}-{s['losses']}-{s['games']-s['wins']-s['losses']} "
              f"({s['win_rate']:.1%}) mean_margin {s['mean_margin']:+,.0f} errors {s['errors']}")


if __name__ == "__main__":
    main()
