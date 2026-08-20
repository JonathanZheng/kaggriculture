"""Export the 10 route tapes embedded in boatlee_v20 (multi-route agent).

Tapes land in agent/tapes/v20/ as <name>.json so route-level A/B can test each
market plan (e.g. the new-3Q FERT:2932 plan) against our E279 tapes without the
full wrapper.

Run: python3 agent/export_v20_tapes.py
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, "agent")

SRC = "agent/opponents/notebooks/2026-08-20/boatlee_v20_main.py"
OUT = Path("agent/tapes/v20")

spec = importlib.util.spec_from_file_location("bv20", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

TAPES = {
    "10C4S_3Q": m._ACTIONS_10C4S_3Q,
    "8C6S_3Q": m._ACTIONS_8C6S_3Q,
    "6C8S_3Q": m._ACTIONS_6C8S_3Q,
    "6C12S_4Q_first_yarn": m._ACTIONS_6C12S_4Q_FIRST_YARN,
    "6C12S_4Q_second_yarn": m._ACTIONS_6C12S_4Q_SECOND_YARN,
    "LEGACY_10C4S_3Q": m._LEGACY_ACTIONS_10C4S_3Q,
    "LEGACY_8C6S_3Q": m._LEGACY_ACTIONS_8C6S_3Q,
    "LEGACY_6C8S_3Q": m._LEGACY_ACTIONS_6C8S_3Q,
    "LEGACY_6C12S_4Q_first_yarn": m._LEGACY_ACTIONS_6C12S_4Q_FIRST_YARN,
    "LEGACY_6C12S_4Q_second_yarn": m._LEGACY_ACTIONS_6C12S_4Q_SECOND_YARN,
}

OUT.mkdir(parents=True, exist_ok=True)
for name, tape in TAPES.items():
    (OUT / f"{name}.json").write_text(json.dumps(tape))
    print(f"{OUT / name}.json  {len(tape)} steps")
