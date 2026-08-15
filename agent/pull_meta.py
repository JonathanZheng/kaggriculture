"""Pull the CURRENT top-N teams' freshest ladder replays (live leaderboard).

Unlike pull_new_top.py (hardcoded 2026-08-13 snapshot), this reads the live
leaderboard so it stays correct as the field turns over. Replays cached in
replay/; manifest written to replay/meta_manifest_<date>.json.

Run: python3 agent/pull_meta.py [--teams 15] [--games 2]
"""
import argparse
import datetime
import json
import pathlib
import subprocess
import tempfile

CACHE = pathlib.Path(__file__).parent.parent / "replay"
CACHE.mkdir(parents=True, exist_ok=True)


def _cli(args, timeout=180):
    return subprocess.run(["kaggle"] + args, capture_output=True, text=True,
                          timeout=timeout, check=True).stdout


def _parse_table(text):
    """Rows of a kaggle CLI table (skips warning lines, header, rule)."""
    lines = [l for l in text.splitlines() if l.strip()]
    start = 0
    for i, line in enumerate(lines):
        if set(line.strip()) <= set("- "):
            start = i + 1
            break
    rows = []
    for line in lines[start:]:
        cells = [c.strip() for c in line.split("  ") if c.strip()]
        if cells:
            rows.append(cells)
    return rows


def leaderboard(n):
    rows = _parse_table(_cli(["competitions", "leaderboard", "kaggriculture", "-s"]))
    out = []
    for r in rows:
        if not r[0].isdigit():
            continue
        out.append((int(r[0]), r[1], float(r[-1])))
        if len(out) >= n:
            break
    return out


def find_episodes(team_id, games_per_team, submissions_per_team=2):
    out = []
    try:
        subs = _parse_table(_cli(["competitions", "team-submissions", str(team_id)]))
    except Exception:  # noqa: BLE001
        return out
    for sub in subs[:submissions_per_team]:
        sub_id = sub[0]
        if not sub_id.isdigit():
            continue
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
                           cwd=td, capture_output=True, timeout=600, check=True)
        except Exception as e:  # noqa: BLE001
            print(f"  pull {episode_id} failed: {e}", flush=True)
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
    ap.add_argument("--teams", type=int, default=15)
    ap.add_argument("--games", type=int, default=2)
    args = ap.parse_args()
    top = leaderboard(args.teams)
    print(f"leaderboard: {len(top)} teams", flush=True)
    manifest = []
    for tid, name, score in top:
        picks = find_episodes(tid, args.games)
        print(f"{name:32} {tid} {score}: {len(picks)} episodes", flush=True)
        for episode_id, sub_id, created in picks:
            replay = pull(episode_id)
            if not replay or len(replay.get("steps", [])) < 719:
                continue
            names = (replay.get("info") or {}).get("TeamNames", [])
            rewards = [s.get("reward") for s in replay["steps"][-1]]
            manifest.append({"name": name, "score": score, "team_id": tid,
                             "episode_id": episode_id, "submission_id": sub_id,
                             "created": created, "teams": names, "banks": rewards,
                             "module_version": replay.get("module_version")})
            print(f"    ep {episode_id} {names} banks {rewards}", flush=True)
    stamp = datetime.date.today().isoformat()
    out = CACHE / f"meta_manifest_{stamp}.json"
    out.write_text(json.dumps(manifest, indent=1))
    print(f"\nsaved {len(manifest)} games -> {out}", flush=True)


if __name__ == "__main__":
    main()
