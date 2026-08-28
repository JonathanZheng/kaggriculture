"""Pull + analyze the old v14 (55824460) ladder games.
Usage: python3 agent/pull_v14_games.py
"""
import glob
import json
import pathlib
import subprocess
import tempfile

SUB = "55824460"
CACHE = pathlib.Path(__file__).parent.parent / "kaggriculture-data" / "episodes" / "pulled"
CACHE.mkdir(parents=True, exist_ok=True)


def _cli(args, timeout=180):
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


def pull(episode_id):
    cache_file = CACHE / f"{episode_id}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text())
    with tempfile.TemporaryDirectory() as td:
        try:
            subprocess.run(["kaggle", "competitions", "replay", str(episode_id)],
                           cwd=td, capture_output=True, timeout=300, check=True)
            files = glob.glob(str(pathlib.Path(td) / "episode-*.json"))
            if not files:
                return None
            replay = json.loads(open(files[0]).read())
            cache_file.write_text(json.dumps(replay))
            return replay
        except Exception as e:
            print(f"  pull {episode_id} failed: {e}")
            return None


def main():
    eps = _parse_table(_cli(["competitions", "episodes", SUB]))
    pub = [e for e in eps if "PUBLIC" in e[-1]]
    print(f"{SUB}: {len(eps)} episodes, {len(pub)} public")
    games = []
    for ep in pub:
        episode_id = int(ep[0])
        replay = pull(episode_id)
        if not replay:
            continue
        names = (replay.get("info") or {}).get("TeamNames", [])
        rewards = [s.get("reward") for s in replay["steps"][-1]]
        games.append({"ep": episode_id, "names": names, "banks": rewards})
    out = pathlib.Path(__file__).parent / "v14_old_games.json"
    out.write_text(json.dumps(games, indent=1))
    print(f"saved {len(games)} games -> {out}")


if __name__ == "__main__":
    main()
