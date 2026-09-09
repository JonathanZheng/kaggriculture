"""Build candidate_v15_<VARIANT>.py: the v43 base + the v15 overlay.
Usage: V15_VARIANT=F3 python3 agent/build_v15_main.py [--ship]
"""
import os
import pathlib
import sys

BASE = pathlib.Path(__file__).parent / "opponents" / "notebooks" / "2026-08-24" / \
    "kaitofukami_v43__main.py"
OVERLAY = pathlib.Path(__file__).parent / "v15_overlay.py"
variant = os.environ.get("V15_VARIANT", "F0")
OUT = pathlib.Path(__file__).parent / f"candidate_v15_{variant}.py"
MAIN = pathlib.Path(__file__).parent / "main.py"

base_src = BASE.read_text()
overlay_src = OVERLAY.read_text()
lines = overlay_src.splitlines()
body = "\n".join(l for l in lines if not l.startswith('"""'))
body = body.split("import os", 1)[1]
body = "import os" + body
body = body.replace(
    'os.environ.get("V15_VARIANT", "F0")',
    f'os.environ.get("V15_VARIANT", "{variant}")',
)
body = body.replace(
    'os.environ.get("V15_PEAK_PRICE", "46.0")',
    'os.environ.get("V15_PEAK_PRICE", "44.0")',
)
body = body.replace(
    'os.environ.get("V15_PEAK_MAX", "15")',
    'os.environ.get("V15_PEAK_MAX", "25")',
)
body = body.replace(
    'os.environ.get("V15_FLOOD_MIN", "450")',
    f'os.environ.get("V15_FLOOD_MIN", "{os.environ.get("V15_FLOOD_MIN", "450")}")',
)
body = body.replace(
    'os.environ.get("V15_FLOOD_WIN", "96")',
    f'os.environ.get("V15_FLOOD_WIN", "{os.environ.get("V15_FLOOD_WIN", "96")}")',
)

out = base_src + "\n\n" + body
OUT.write_text(out)
print(f"wrote {OUT} ({len(out)} bytes)")

if "--ship" in sys.argv:
    MAIN.write_text(out)
    print(f"wrote {MAIN} ({len(out)} bytes)")
