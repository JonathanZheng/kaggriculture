"""Build candidate_v13.py: the v12 (v21-r1 base + seed-trim) + the v13
wheat-hedge layer.

Usage: python3 agent/build_v13_main.py [--ship]
  (--ship also writes agent/main.py)
"""
import pathlib
import sys

BASE = pathlib.Path(__file__).parent / "candidate_v12.py"
OVERLAY = pathlib.Path(__file__).parent / "v13_overlay.py"
OUT = pathlib.Path(__file__).parent / "candidate_v13.py"
MAIN = pathlib.Path(__file__).parent / "main.py"

base_src = BASE.read_text()
overlay_src = OVERLAY.read_text()
lines = overlay_src.splitlines()
body = "\n".join(l for l in lines if not l.startswith('"""'))
body = body.split("_V13_HEDGE_ON = True", 1)[1]
body = "_V13_HEDGE_ON = True" + body

out = base_src + "\n\n" + body
OUT.write_text(out)
print(f"wrote {OUT} ({len(out)} bytes)")

if "--ship" in sys.argv:
    MAIN.write_text(out)
    print(f"wrote {MAIN} ({len(out)} bytes)")
