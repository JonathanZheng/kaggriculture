"""Ladder loss report for a submission: pull its public episodes, classify the
families, diff the premium sell schedules, and summarize each game.

Usage: python3 agent/ladder_loss_report.py <submission_id> [n_episodes]
"""
import collections
import glob
import json
import os
import subprocess
import sys
import tempfile

CACHE = os.path.expanduser("~/.kaggle_replay_cache")


def cli(args):
    return subprocess.run(["kaggle"] + args, capture_output=True, text=True,
                          timeout=300, check=True).stdout


def table(text):
    rows = []
    for line in text.strip().splitlines()[2:]:
        cells = [c.strip() for c in line.split("  ") if c.strip()]
        if cells:
            rows.append(cells)
    return rows


def pull(episode_id):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"{episode_id}.json")
    if os.path.exists(path):
        return json.loads(open(path).read())
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["kaggle", "competitions", "replay", str(episode_id)],
                       cwd=td, capture_output=True, timeout=300, check=True)
        files = glob.glob(os.path.join(td, "episode-*.json"))
        if not files:
            return None
        replay = json.loads(open(files[0]).read())
        open(path, "w").write(json.dumps(replay))
        return replay


def herd(obs, seat):
    farm = (obs.get("farms") or [{}])[seat]
    cows = sheep = 0
    for row in farm.get("tiles", []):
        for t in row:
            if not isinstance(t, dict):
                continue
            cows += int(t.get("animal") == "COW")
            sheep += int(t.get("animal") == "SHEEP")
    return cows, sheep


def premium_sells(ep, seat):
    out = []
    for i, frame in enumerate(ep.get("steps", [])):
        a = frame[seat].get("action") or {}
        for o in a.get("market", []) or []:
            if len(o) >= 3 and o[0] == "SELL" and o[1] in ("MELON", "MILK", "STRAWBERRY", "WOOL"):
                out.append((i, o[1], o[2]))
    return out


def main():
    sub_id = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    episodes = table(cli(["competitions", "episodes", sub_id]))
    picked = 0
    for row in episodes:
        if picked >= n:
            break
        ep_id = int(row[0])
        if "PUBLIC" not in row[-1] or "COMPLETED" not in row[3]:
            continue
        replay = pull(ep_id)
        if not replay:
            continue
        steps = replay.get("steps", [])
        if len(steps) < 719:
            continue
        names = (replay.get("info") or {}).get("TeamNames", [])
        banks = [s.get("reward") or 0 for s in steps[-1]]
        obs = steps[-1][0].get("observation", {})
        h0, h1 = herd(obs, 0), herd(obs, 1)
        winner = 0 if banks[0] > banks[1] else 1
        s0, s1 = premium_sells(replay, 0), premium_sells(replay, 1)
        m0 = {(i, it): q for i, it, q in s0}
        m1 = {(i, it): q for i, it, q in s1}
        lead0 = sum(1 for i, it, q in s0 if (i, it) not in m1)
        lead1 = sum(1 for i, it, q in s1 if (i, it) not in m0)
        print(f"ep {ep_id} {names[0][:18]:20} C{h0[0]}S{h0[1]} vs {names[1][:18]:20} C{h1[0]}S{h1[1]}  "
              f"banks {banks[0]:>8,.0f}/{banks[1]:>8,.0f}  winner {winner}  "
              f"preempted-sells {lead0}/{lead1}")
        picked += 1


if __name__ == "__main__":
    main()
