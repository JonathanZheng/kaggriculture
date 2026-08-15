"""Extract the #1 player's full action tape from one 1.32.7 replay.

Outputs `replay/tape_kawashigi_93263506.json`: one entry per step, aligned so
entry[i] is the action to take AFTER observing step i (replay step i+1's
action). Also prints a day-by-day behavioral digest for the analysis pass.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

EP = "93263506"
SEAT = 0

raw = json.load(open(f"replay/{EP}.json"))
steps = raw["steps"]

tape = []
digest = defaultdict(lambda: Counter())
for i in range(len(steps) - 1):
    rec = steps[i + 1][SEAT]
    act = rec["action"]
    tape.append(act)
    obs = steps[i][SEAT]["observation"]
    day = obs["day"]
    hour = obs["hour"]
    for ua in [act.get("farmer")] + list(act.get("hands", [])):
        if ua:
            digest[(day, "farmer" if ua is act.get("farmer") else "hand")][ua[0]] += 1
    for o in act.get("market", []):
        if o:
            digest[(day, "market")][o[0]] += 1

json.dump(tape, open(f"replay/tape_{EP}.json", "w"))

print("tape length:", len(tape), "entries (720 steps -> 719 actions)")
print("\n=== farmer + hands ops by day (first 14 days) ===")
for d in range(14):
    f = digest[(d, "farmer")]
    h = digest[(d, "hand")]
    m = digest[(d, "market")]
    print(f"d{d:2d} farmer[{sum(f.values()):2d}]{dict(f)} hands[{sum(h.values()):3d}]{dict(h)} market[{sum(m.values()):2d}]{dict(m)}")

print("\n=== market order inventory (all days) ===")
m_all = Counter()
for d in range(30):
    m_all.update(digest[(d, "market")])
print(dict(m_all))

print("\n=== hand ops totals ===")
h_all = Counter()
for d in range(30):
    h_all.update(digest[(d, "hand")])
print(dict(h_all))
