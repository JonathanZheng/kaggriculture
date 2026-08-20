"""Build candidate_v11.py = multi-route base (boatlee_v20) + v11 overlay.

Also mirrors the artifact to agent/opponents/ours_v11_main.py for testing, and
(only when --ship) writes agent/main.py.

Run: python3 agent/build_v11_main.py [--ship]
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent.parent
BASE = ROOT / "agent" / "candidate_v11_base.py"
OVERLAY = ROOT / "agent" / "v11_overlay.py"
OUT = ROOT / "agent" / "candidate_v11.py"
MIRROR = ROOT / "agent" / "opponents" / "ours_v11_main.py"

base = BASE.read_text()
# rename the base entry point so the overlay can wrap it
base = base.replace("def agent(obs):", "def _V11_BASE_AGENT(obs):", 1)
# _V11_BASE_AGENT's own body references nothing that needs renaming (it defines
# the pipeline; _kaggle_submission_entrypoint references `agent` - fix below)
base = base.replace("def _kaggle_submission_entrypoint(obs):\n    return agent(obs)",
                    "def _kaggle_submission_entrypoint(obs):\n    return _V11_BASE_AGENT(obs)")

overlay = OVERLAY.read_text()
# the overlay defines agent = _v11_agent; make sure the base's trailing
# `agent` references (if any) point at the final entrypoint
candidate = base.rstrip() + "\n\n\n# ============ v11 overlay ============\n" + overlay
OUT.write_text(candidate)
MIRROR.write_text(candidate)
print(f"candidate written: {OUT} ({OUT.stat().st_size:,} B)")

if "--ship" in sys.argv:
    (ROOT / "agent" / "main.py").write_text(candidate)
    print("main.py updated")
