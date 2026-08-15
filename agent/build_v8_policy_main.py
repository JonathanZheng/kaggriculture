"""Build the v8 adaptive-tape candidate: the v7 tape + the shop-adaptive
crop override, self-contained (candidate_v8.py) with the platform
entrypoints."""
import pathlib
import re

ROOT = pathlib.Path(__file__).parent.parent
OUT = ROOT / "agent" / "candidate_v8.py"

V7 = ROOT / "agent" / "v7"
V8 = ROOT / "agent" / "v8"
MODULES = ["constants", "economy", "world", "meta", "planner", "jobs",
           "market"]
V8_MODULES = ["meta", "planner"]

IMPORT_RE = re.compile(
    r"^from \.\.?[a-z0-9_]+(?:\.[a-z0-9_]+)* import \((?:[^)]|\n)*\)\n"
    r"|^from \.\.?[a-z0-9_]+(?:\.[a-z0-9_]+)* import [^(\n].*\n",
    re.MULTILINE)

parts = []
parts.append("import json\n\n# ==== kaggriculture 1.32.7 constants and views ====")
for name in MODULES:
    src = (V7 / f"{name}.py").read_text()
    src = IMPORT_RE.sub("", src)
    parts.append(f"\n# ==== agent/v7/{name}.py ====\n{src}")

parts.append("\n# ==== v8 adaptive targets and planner ====")
for name in V8_MODULES:
    src = (V8 / f"{name}.py").read_text()
    src = IMPORT_RE.sub("", src)
    parts.append(f"\n# ==== agent/v8/{name}.py ====\n{src}")

parts.append("\n# ==== v8 adaptive tape agent ====")
lib = (ROOT / "agent" / "v8_tape_lib.py").read_text()
lib = IMPORT_RE.sub("", lib)
tape = (ROOT / "agent" / "tapes" / "tape_kawashigi_93263506.json").read_text()
lib = lib.replace("%TAPE%", tape)
parts.append(lib)

candidate = "\n".join(parts)
OUT.write_text(candidate)

mirror = ROOT / "agent" / "opponents" / "ours_v8_main.py"
mirror.write_text(candidate)

print(f"candidate written: {OUT} ({OUT.stat().st_size:,} B)")
