"""Build the clone agents for the v14 loss-opponents (tape agents from their
replays in the loss games). Verification: the v14-vs-clone battery must show
the clones producing their original production-level banks (not broken).

Usage: python3 agent/build_clones.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from route_lib import extract_tape  # noqa: E402

PULLED = pathlib.Path(__file__).parent.parent / "kaggriculture-data" / "episodes" / "pulled"
OUT = pathlib.Path(__file__).parent / "opponents" / "clones"
OUT.mkdir(parents=True, exist_ok=True)

CLONES = [
    ("wennan_cao", 101099250, 1),
    ("an_v1", 101119846, 1),
    ("grigorii_iu", 101140374, 1),
    ("ujjwal_pardeshi", 101094672, 1),
]

TEMPLATE = '''"""Clone of {name} (tape from ep {ep}, seat {seat} of the v14 loss games)."""
import copy
import sys

sys.path.insert(0, "agent")


def _step(obs):
    try:
        return int(obs.get("step", 0) or 0)
    except (TypeError, ValueError):
        return 0


_TAPE = {tape}


def agent(obs, configuration=None):
    t = min(max(0, _step(obs)), len(_TAPE) - 1)
    return copy.deepcopy(_TAPE[t])


def _kaggle_submission_entrypoint(obs, configuration=None):
    return agent(obs, configuration)
'''

for name, ep, seat in CLONES:
    replay = json.loads((PULLED / f"{ep}.json").read_text())
    tape = extract_tape(replay["steps"], seat)
    out = OUT / f"clone_{name}.py"
    out.write_text(TEMPLATE.format(name=name, ep=ep, seat=seat,
                                   tape=json.dumps(tape)))
    print(f"wrote {out} ({len(tape)} steps)")
