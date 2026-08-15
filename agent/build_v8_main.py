"""Build the v8 candidate: #1's tape + v7 modules + the adaptive overlay,
self-contained (candidate_v8.py) with the platform entrypoints."""
import pathlib
import re

ROOT = pathlib.Path(__file__).parent.parent
OUT = ROOT / "agent" / "candidate_v8.py"

V7 = ROOT / "agent" / "v7"
MODULES = ["constants", "economy", "world", "meta", "planner", "jobs",
           "market"]

IMPORT_RE = re.compile(r"^from \.[a-z_]* import \([^)]*\)\n|^from \.[a-z_]* import .*\n",
                       re.MULTILINE)

parts = []
parts.append("import json\n\n# ==== kaggriculture 1.32.7 constants and views ====")
for name in MODULES:
    src = (V7 / f"{name}.py").read_text()
    src = IMPORT_RE.sub("", src)
    parts.append(f"\n# ==== agent/v7/{name}.py ====\n{src}")

parts.append("\n# ==== v8: tape + adaptive overlay ====")
lib = (ROOT / "agent" / "top_tape_lib.py").read_text()
lib = re.sub(r"^from \.v7\.[a-z_]* import .*\n", "", lib, flags=re.MULTILINE)
tape = (ROOT / "agent" / "tapes" / "tape_kawashigi_93141393.json").read_text()
lib = lib.replace("%TAPE%", tape)
parts.append(lib)

candidate = "\n".join(parts)
OUT.write_text(candidate)

mirror = ROOT / "agent" / "opponents" / "ours_v8_main.py"
mirror.write_text(candidate)

print(f"candidate written: {OUT} ({OUT.stat().st_size:,} B)")
