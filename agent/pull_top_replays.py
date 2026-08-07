"""Pull the current top teams' freshest replays via the Kaggle API and save
their seat-tapes as evaluation-pool opponents.

Usage:
    python3 agent/pull_top_replays.py --teams 10 --games 2
"""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from route_lib import extract_tape

DATA = pathlib.Path(__file__).parent.parent / "kaggriculture-data" / "episodes"
OUT_DIR = pathlib.Path(__file__).parent / "routes" / "meta_routes"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Current leaderboard teams (team_id -> name), from `kaggle competitions leaderboard`
TOP_TEAMS = {
    16661667: "WufangHong",
    16630516: "Seb",
    16663668: "sleepyai",
    16637597: "venks",
    16622198: "THUNDER",
    16668630: "Keito",
    16667479: "LeonChristians",
    16654742: "Aastik",
    16680065: "Vishodhan",
    16673370: "Jeova",
    16634143: "manual_player",
    16663928: "Auxileon",
    16658931: "somewhere_after",
    16662883: "OceanMix",
    16674744: "Burhan",
    16665125: "DavidSchindler",
}


def find_episodes(team_ids, games_per_team, min_rating=2700.0, after="2026-08-03"):
    import pandas as pd
    ep = pd.read_csv(DATA / "episodes.csv")
    pub = ep[ep["type"] == "EPISODE_TYPE_PUBLIC"].copy()
    pub["maxr"] = pub[["rating_0", "rating_1"]].max(axis=1)
    pub = pub[pub["create_time"] >= after]
    out = []  # (episode_id, seat, team_id, rating, create_time)
    for tid in team_ids:
        m = pub[(pub["team_0"] == tid) | (pub["team_1"] == tid)]
        m = m[m["maxr"] >= min_rating]
        # prefer the team's most RECENT strong games, then highest-rated among them
        recent = m.sort_values("create_time", ascending=False).head(games_per_team * 4)
        for _, r in recent.sort_values("rating_0", ascending=False).head(games_per_team).iterrows():
            seat = 0 if r["team_0"] == tid else 1
            rating = r["rating_0"] if seat == 0 else r["rating_1"]
            out.append((int(r["episode_id"]), seat, tid, float(rating), r["create_time"]))
    return out


def pull_episode(episode_id):
    """Download via kaggle CLI into a fresh temp dir; returns the parsed replay."""
    with tempfile.TemporaryDirectory() as td:
        try:
            subprocess.run(
                ["kaggle", "competitions", "replay", str(episode_id)],
                cwd=td, capture_output=True, timeout=300, check=True,
            )
        except Exception as e:  # noqa: BLE001
            print(f"  pull {episode_id} failed: {e}")
            return None
        import glob
        files = glob.glob(str(pathlib.Path(td) / "episode-*.json"))
        if not files:
            return None
        return json.loads(open(files[0]).read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--teams", type=int, default=10)
    ap.add_argument("--games", type=int, default=2)
    args = ap.parse_args()

    team_ids = list(TOP_TEAMS.keys())[: args.teams]
    picks = find_episodes(team_ids, args.games)
    print(f"picked {len(picks)} episodes from {args.teams} teams")

    # cache pulled replays so re-runs don't re-download
    cache_dir = DATA / "pulled"
    cache_dir.mkdir(exist_ok=True)

    manifest = []
    for episode_id, seat, tid, rating, created in picks:
        cache_file = cache_dir / f"{episode_id}.json"
        if cache_file.exists():
            replay = json.loads(cache_file.read_text())
        else:
            replay = pull_episode(episode_id)
            if replay:
                cache_file.write_text(json.dumps(replay))
        if not replay or len(replay.get("steps", [])) < 719:
            print(f"  ep {episode_id}: unusable, skipping")
            continue
        tape = extract_tape(replay["steps"], seat)
        if not tape:
            continue
        name = TOP_TEAMS[tid]
        out = OUT_DIR / f"{name}_ep{episode_id}_s{seat}.json"
        out.write_text(json.dumps(tape))
        manifest.append({
            "name": name, "team_id": tid, "episode_id": episode_id,
            "seat": seat, "rating": rating, "created": created,
            "seed": (replay.get("info") or {}).get("seed"),
            "module_version": replay.get("module_version"),
            "path": str(out),
            "bank": (replay.get("steps") or [{}])[-1][seat].get("reward"),
        })
        print(f"  {name:16} ep {episode_id} s{seat} r{rating:7.1f} "
              f"bank {manifest[-1]['bank']:>9,.0f} ver {replay.get('module_version')}")

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"\nsaved {len(manifest)} routes to {OUT_DIR}")


if __name__ == "__main__":
    main()
