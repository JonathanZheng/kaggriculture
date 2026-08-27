"""Build candidate_v12.py: the v21-r1 public-state route portfolio base
+ our v12 overlay (seed-trim + herd-gated fert arm + opponent-schedule
manipulation).

Usage: python3 agent/build_v12_main.py [--ship]
  (--ship also writes agent/main.py)
"""
import pathlib
import sys

BASE = pathlib.Path(__file__).parent / "opponents" / "notebooks" / "2026-08-24" / \
    "boatlee_v21-r1-public-state-route-portfolio__main.py"
OVERLAY = pathlib.Path(__file__).parent / "v12_overlay.py"
OUT = pathlib.Path(__file__).parent / "candidate_v12.py"
MAIN = pathlib.Path(__file__).parent / "main.py"

base_src = BASE.read_text()
overlay_src = OVERLAY.read_text()
# strip the overlay's module docstring header
lines = overlay_src.splitlines()
body = "\n".join(l for l in lines if not l.startswith('"""'))
body = body.split('import math as _v12_math', 1)[1]
body = "import math as _v12_math" + body

out = base_src + "\n\n" + body
OUT.write_text(out)
print(f"wrote {OUT} ({len(out)} bytes)")

if "--ship" in sys.argv:
    MAIN.write_text(out)
    print(f"wrote {MAIN} ({len(out)} bytes)")
