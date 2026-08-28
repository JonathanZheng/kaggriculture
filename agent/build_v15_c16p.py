"""Build candidate_v15_C16P.py: the v14-C16 base + the v15 peak layer."""
import os
import pathlib

BASE = pathlib.Path(__file__).parent / "candidate_v14_C16.py"
OVERLAY = pathlib.Path(__file__).parent / "v15_overlay.py"
OUT = pathlib.Path(__file__).parent / "candidate_v15_C16P.py"

base_src = BASE.read_text()
overlay_src = OVERLAY.read_text()
lines = overlay_src.splitlines()
body = "\n".join(l for l in lines if not l.startswith('"""'))
body = body.split("import os", 1)[1]
body = "import os" + body
body = body.replace('os.environ.get("V15_VARIANT", "F0")', 'os.environ.get("V15_VARIANT", "C16P")')
# MM off: the base's own C16 MM is active; only the peaks layer is ours
body = body.replace('_V15_MM_SPECS.get(_V15_VARIANT)', '{"C16P": None}.get(_V15_VARIANT, {})')

out = base_src + "\n\n" + body
OUT.write_text(out)
print(f"wrote {OUT} ({len(out)} bytes)")
