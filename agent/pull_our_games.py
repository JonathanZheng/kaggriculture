"""Pull our recent ladder games via the Kaggle API.

For each of our submission IDs: `kaggle competitions episodes <sub_id>` ->
episode IDs -> `kaggle competitions replay <episode_id>` -> cache in
kaggriculture-data/episodes/pulled/.

Run: python3 agent/pull_our_games.py
"""
import json
import pathlib
import subprocess

DATA = pathlib.Path(__file__).parent.parent / "kaggriculture-data" / "episodes"
CACHE = DATA / "pulled"
CACHE.mkdir(parents=True, exist_ok=True)

OUR_SUBMISSIONS = [
    ("55353890", "v2-retry"),
    ("55344888", "v6"),
    ("55343027", "v5"),
    ("55340398", "v3"),
    ("55331960", "v2"),
    ("55327558", "v1"),
]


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


def pull_episode(episode_id):
    cache_file = CACHE / f"{episode_id}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text())
    try:
        _cli(["competitions", "replay", str(episode_id)], timeout=300)
    except Exception as e:  # noqa: BLE001
        print(f"  pull {episode_id} failed: {e}")
        return None
    import glob
    import tempfile
    # replay writes to cwd; run in temp dir
    with tempfile.TemporaryDirectory() as td:
        try:
            subprocess.run(
                ["kaggle", "competitions", "replay", str(episode_id)],
                cwd=td, capture_output=True, timeout=300, check=True)
            files = glob.glob(str(pathlib.Path(td) / "episode-*.json"))
            if not files:
                return None
            replay = json.loads(open(files[0]).read())
            cache_file.write_text(json.dumps(replay))
            return replay
        except Exception as e:  # noqa: BLE001
            print(f"  pull {episode_id} failed: {e}")
            return None


def main():
    for sub_id, tag in OUR_SUBMISSIONS:
        try:
            eps = _parse_table(_cli(["competitions", "episodes", sub_id]))
        except Exception as e:  # noqa: BLE001
            print(f"{tag} {sub_id}: episodes failed: {e}")
            continue
        pub = [e for e in eps if "PUBLIC" in e[-1]]
        print(f"{tag} {sub_id}: {len(eps)} episodes, {len(pub)} public")
        for ep in pub[:30]:
            episode_id = int(ep[0])
            replay = pull_episode(episode_id)
            if not replay:
                continue
            names = (replay.get("info") or {}).get("TeamNames", [])
            rewards = [s.get("reward") for s in replay["steps"][-1]]
            print(f"  ep {episode_id} {names} banks {rewards} "
                  f"ver {replay.get('module_version')}")


if __name__ == "__main__":
    main()
