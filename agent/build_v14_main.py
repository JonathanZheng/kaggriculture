"""Build candidate_v14_<VARIANT>.py: the v43 base + the v14 config overlay.

Usage: V14_VARIANT=C2 python3 agent/build_v14_main.py [--ship]
"""
import os
import pathlib
import sys

BASE = pathlib.Path(__file__).parent / "opponents" / "notebooks" / "2026-08-24" / \
    "kaitofukami_v43__main.py"
OVERLAY = pathlib.Path(__file__).parent / "v14_overlay.py"
variant = os.environ.get("V14_VARIANT", "C1")
OUT = pathlib.Path(__file__).parent / f"candidate_v14_{variant}.py"
MAIN = pathlib.Path(__file__).parent / "main.py"

base_src = BASE.read_text()
overlay_src = OVERLAY.read_text()
lines = overlay_src.splitlines()
body = "\n".join(l for l in lines if not l.startswith('"""'))
body = body.split("import os", 1)[1]
body = "import os" + body
body = body.replace(
    'os.environ.get("V14_VARIANT", "C1")',
    f'os.environ.get("V14_VARIANT", "{variant}")',
)

out = base_src + "\n\n" + body
OUT.write_text(out)
print(f"wrote {OUT} ({len(out)} bytes)")

if "--ship" in sys.argv:
    MAIN.write_text(out)
    print(f"wrote {MAIN} ({len(out)} bytes)")
