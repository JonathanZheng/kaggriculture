"""Pull the CURRENT top-20 teams' freshest ladder replays (2026-08-13).

Leaderboard snapshot (2026-08-13): カワシギ 3238.1 ... Aqib Raza 3032.0.
The Aug-8 top-17 (Wufang, Seb, kakuteki, BHackers, ...) are gone from the
top-20 — the meta turned over. Replays cached in replay/.

Run: python3 agent/pull_new_top.py [--teams 20] [--games 2]
"""
import argparse
import json
import pathlib
import subprocess
import tempfile

CACHE = pathlib.Path(__file__).parent.parent / "replay"
CACHE.mkdir(parents=True, exist_ok=True)

TOP_TEAMS = {
    16677252: "kawashigi",
    16659081: "JALKARNA_GAUTAM",
    16676904: "researchstudio_site",
    16681405: "Yusuke_Hayashi",
    16671088: "jasonstillchasin",
    16678534: "Filip_Strzalka",
    16655255: "MalelizarazoP",
    16626332: "Nazmus_Sakib_Anik",
    16671376: "Lebxgue",
    16644565: "Suda",
    16708546: "Blue_Rain",
    16658038: "Khanh",
    16654490: "Furious_Monk",
    16640368: "Nkosi_Ndwandwe",
    16639250: "Hamed_Seyed-allaei",
    16658382: "vladee",
    16663867: "Steve421471",
    16661743: "Sergey_Kutepov",
    16673205: "Arda_Ceylan",
    16654715: "Aqib_Raza",
}


def _cli(args, timeout=120):
    return subprocess.run(["kaggle"] + args, capture_output=True, text=True,
                          timeout=timeout, check=True).stdout


def _parse_table(text):
    rows = []
    for line in text.strip().splitlines()[2:]:
        if not line.strip():
            continue
        cells = [c.strip() for c in line.split("  ") if c.strip()]
        if cells:
            rows.append(cells)
    return rows


def find_episodes(team_id, games_per_team, submissions_per_team=2):
    out = []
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
        for ep in eps:
            if len(out) >= games_per_team:
                return out
            if "PUBLIC" not in ep[-1] or "COMPLETED" not in ep[3]:
                continue
            out.append((int(ep[0]), int(sub_id), ep[1]))
    return out


def pull(episode_id):
    cache_file = CACHE / f"{episode_id}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text())
    with tempfile.TemporaryDirectory() as td:
        try:
            subprocess.run(["kaggle", "competitions", "replay", str(episode_id)],
                           cwd=td, capture_output=True, timeout=300, check=True)
        except Exception as e:  # noqa: BLE001
            print(f"  pull {episode_id} failed: {e}")
            return None
        import glob
        files = glob.glob(str(pathlib.Path(td) / "episode-*.json"))
        if not files:
            return None
        replay = json.loads(open(files[0]).read())
        cache_file.write_text(json.dumps(replay))
        return replay


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--teams", type=int, default=20)
    ap.add_argument("--games", type=int, default=2)
    args = ap.parse_args()
    manifest = []
    for tid, name in list(TOP_TEAMS.items())[: args.teams]:
        picks = find_episodes(tid, args.games)
        print(f"{name:22} {tid}: {len(picks)} episodes")
        for episode_id, sub_id, created in picks:
            replay = pull(episode_id)
            if not replay or len(replay.get("steps", [])) < 719:
                continue
            names = (replay.get("info") or {}).get("TeamNames", [])
            rewards = [s.get("reward") for s in replay["steps"][-1]]
            manifest.append({"name": name, "team_id": tid, "episode_id": episode_id,
                             "submission_id": sub_id, "created": created,
                             "teams": names, "banks": rewards,
                             "module_version": replay.get("module_version")})
            print(f"    ep {episode_id} {names} banks {rewards}")
    out = CACHE / "new_top_manifest.json"
    out.write_text(json.dumps(manifest, indent=1))
    print(f"\nsaved {len(manifest)} games -> {out}")


if __name__ == "__main__":
    main()
