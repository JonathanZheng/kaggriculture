"""Build a combined v15-v2 candidate: base module + overlay appended."""
import os
import pathlib

BASE = os.environ.get("V15V2_BASE", "agent/opponents/notebooks/2026-09-02/harvestforge_2900.py")
OUT = os.environ.get("V15V2_OUT", "agent/candidate_v15v2.py")
OVERLAY = pathlib.Path(__file__).parent / "v15v2_overlay.py"

base_src = pathlib.Path(BASE).read_text()
overlay_src = OVERLAY.read_text()
lines = overlay_src.splitlines()
body = "\n".join(l for l in lines if not l.startswith('"""'))
body = body.split("import importlib.util", 1)[1]
body = "import importlib.util" + body
# the base module file path defaults to the notebook path at build time
base_name = BASE.split("/")[-1]
body = body.replace(
    'os.environ.get("V15V2_BASE", "harvestforge_2900")',
    f'os.environ.get("V15V2_BASE", "{BASE}")',
)

out = base_src + "\n\n" + body
pathlib.Path(OUT).write_text(out)
print(f"wrote {OUT} ({len(out)} bytes)")
