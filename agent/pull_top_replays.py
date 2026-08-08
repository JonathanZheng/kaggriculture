"""Pull the current top teams' freshest replays via the Kaggle API and save
their seat-tapes as evaluation-pool opponents.

Two discovery paths:
- default: team-submissions -> episodes -> replay (freshest games; works for
  teams absent from the dataset crawl; e.g. kakuteki's Aug-8 games)
- --from-dataset: episodes.csv crawl (older, ~Aug-6 max)

Usage:
    python3 agent/pull_top_replays.py --teams 12 --games 2
    python3 agent/pull_top_replays.py --teams 12 --games 2 --from-dataset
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
# 2026-08-08: Seb 3156.5, kakuteki 3151.6, Mohit Rao 3114.8, BHackers 3097.3,
# Dandan Li 3083.1, sleepyai 3069.6, Leon 3067.2, Wufang 3061.4, Ueddy 3059.9,
# Yoganjaneyulu 3032.0, Jince 3031.8, Yvonne 3029.7, Nomaan 3025.9, Trushin 3024.9,
# Akhil 3023.9, Arturo 3022.7, Knight 3016.3.
TOP_TEAMS = {
    16630516: "Seb",
    16663229: "kakuteki",
    16665841: "MohitRao",
    16665337: "BHackers",
    16667052: "DandanLi",
    16663668: "sleepyai",
    16667479: "LeonChristians",
    16661667: "WufangHong",
    16623451: "Ueddy",
    16656807: "Yoganjaneyulu",
    16669926: "Jince",
    16685047: "Yvonne",
    16669191: "MohammedNomaan",
    16670276: "EgorTrushin",
    16663649: "AkhilChinta",
    16658287: "ArturoSirvent",
    16651244: "KnightOfFavonius",
    16637597: "venks",
    16622198: "THUNDER",
    16668630: "Keito",
}


def _cli(args, timeout=120):
    return subprocess.run(["kaggle"] + args, capture_output=True, text=True,
                          timeout=timeout, check=True).stdout


def _parse_table(text):
    rows = []
    for line in text.strip().splitlines()[2:]:  # skip header + dashes
        if not line.strip():
            continue
        cells = [c.strip() for c in line.split("  ") if c.strip()]
        if cells:
            rows.append(cells)
    return rows


def find_episodes_api(team_id, games_per_team, submissions_per_team=2):
    """team -> submissions -> latest public COMPLETED episodes (freshest)."""
    out = []  # (episode_id, submission_id, create_time)
    try:
        subs = _parse_table(_cli(["competitions", "team-submissions", str(team_id)]))
    except Exception:  # noqa: BLE001
        return out
    for sub in subs[:submissions_per_team]:
        sub_id = sub[0]
        try:
            eps = _parse_table(_cli(["competitions", "episodes", sub_id]))
        except Exception:  # noqa: BLE001
            continue
        wanted = games_per_team // max(1, min(submissions_per_team, len(subs)))
        for ep in eps:
            if len(out) >= games_per_team:
                return out
            # columns: id, createTime, endTime, state, type
            if "PUBLIC" not in ep[-1] or "COMPLETED" not in ep[3]:
                continue
            out.append((int(ep[0]), int(sub_id), ep[1]))
            if len(out) >= games_per_team:
                return out
    return out


def find_episodes_dataset(team_ids, games_per_team, min_rating=2700.0, after="2026-08-03"):
    import pandas as pd
    ep = pd.read_csv(DATA / "episodes.csv")
    pub = ep[ep["type"] == "EPISODE_TYPE_PUBLIC"].copy()
    pub["maxr"] = pub[["rating_0", "rating_1"]].max(axis=1)
    pub = pub[pub["create_time"] >= after]
    out = []  # (episode_id, seat, team_id, rating, create_time)
    for tid in team_ids:
        m = pub[(pub["team_0"] == tid) | (pub["team_1"] == tid)]
        m = m[m["maxr"] >= min_rating]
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


def _norm(name):
    return "".join(c.lower() for c in (name or "") if c.isalnum())


def _seat_of(replay, team_name):
    names = (replay.get("info") or {}).get("TeamNames") or []
    target = _norm(team_name)
    if not target:
        return None
    for seat, name in enumerate(names):
        norm = _norm(name)
        if norm == target:
            return seat
    # fallback: containment (e.g. "sleepyai" vs "www.sleepyai.org")
    for seat, name in enumerate(names):
        norm = _norm(name)
        if target in norm or (norm and norm in target):
            return seat
    return None


def save(episode_id, seat, name, rating=None, created=None, submission_id=None):
    cache_dir = DATA / "pulled"
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / f"{episode_id}.json"
    if cache_file.exists():
        replay = json.loads(cache_file.read_text())
    else:
        replay = pull_episode(episode_id)
        if replay:
            cache_file.write_text(json.dumps(replay))
    if not replay or len(replay.get("steps", [])) < 719:
        print(f"  ep {episode_id}: unusable, skipping")
        return None
    if seat is None:
        seat = _seat_of(replay, name)
    if seat is None:
        seat = 0  # fallback: seat 0 tape
        print(f"  ep {episode_id}: team not in TeamNames, using seat 0")
    tape = extract_tape(replay["steps"], seat)
    if not tape:
        return None
    out = OUT_DIR / f"{name}_ep{episode_id}_s{seat}.json"
    out.write_text(json.dumps(tape))
    entry = {
        "name": name, "episode_id": episode_id, "seat": seat,
        "rating": rating, "created": created, "submission_id": submission_id,
        "seed": (replay.get("info") or {}).get("seed"),
        "module_version": replay.get("module_version"),
        "path": str(out),
        "bank": (replay.get("steps") or [{}])[-1][seat].get("reward"),
    }
    print(f"  {name:16} ep {episode_id} s{seat} "
          f"bank {entry['bank']:>9,.0f} ver {replay.get('module_version')}")
    return entry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--teams", type=int, default=12)
    ap.add_argument("--games", type=int, default=2)
    ap.add_argument("--from-dataset", action="store_true",
                    help="use the episodes.csv crawl instead of the live API")
    args = ap.parse_args()

    team_ids = list(TOP_TEAMS.keys())[: args.teams]
    manifest = []

    if args.from_dataset:
        picks = find_episodes_dataset(team_ids, args.games)
        print(f"dataset path: picked {len(picks)} episodes from {args.teams} teams")
        for episode_id, seat, tid, rating, created in picks:
            entry = save(episode_id, seat, TOP_TEAMS[tid], rating=rating,
                         created=created)
            if entry:
                manifest.append(entry)
    else:
        print(f"API path: team-submissions -> episodes for {args.teams} teams "
              f"({args.games} games each)")
        for tid in team_ids:
            name = TOP_TEAMS[tid]
            picks = find_episodes_api(tid, args.games)
            for episode_id, submission_id, created in picks:
                entry = save(episode_id, None, name, created=created,
                             submission_id=submission_id)
                if entry:
                    manifest.append(entry)

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"\nsaved {len(manifest)} routes to {OUT_DIR}")


if __name__ == "__main__":
    main()
