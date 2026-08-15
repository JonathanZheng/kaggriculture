"""Build the hybrid candidate: #1 player's tape + v7 market layer, as one
self-contained module (candidate_top_tape.py) plus a regression mirror
(opponents/ours_top_tape_main.py).

The candidate imports nothing from the repo: agent/v7 modules are inlined,
and the tape JSON is embedded as a string literal.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent.parent
OUT = ROOT / "agent" / "candidate_top_tape.py"

V7 = ROOT / "agent" / "v7"
MODULES = ["constants", "economy", "world", "meta", "planner", "jobs",
           "market"]

# Concatenation puts every name in one namespace, so the relative imports that
# the v7 modules use between themselves are dropped.
IMPORT_RE = re.compile(r"^from \.[a-z_]* import \([^)]*\)\n|^from \.[a-z_]* import .*\n",
                       re.MULTILINE)

parts = []
parts.append("import json\n\n# ==== kaggriculture 1.32.7 constants and views ====")
for name in MODULES:
    src = (V7 / f"{name}.py").read_text()
    src = IMPORT_RE.sub("", src)
    parts.append(f"\n# ==== agent/v7/{name}.py ====\n{src}")

parts.append("\n# ==== hybrid: tape + v7 market layer ====")
lib = (ROOT / "agent" / "top_tape_lib.py").read_text()
lib = re.sub(r"^from \.v7\.[a-z_]* import .*\n", "", lib, flags=re.MULTILINE)
tape = (ROOT / "replay" / "tape_93263506.json").read_text()
lib = lib.replace("%TAPE%", tape)
parts.append(lib)

candidate = "\n".join(parts)
OUT.write_text(candidate)

mirror = ROOT / "agent" / "opponents" / "ours_top_tape_main.py"
mirror.write_text(candidate.replace("agent = TopTapeAgent(_TAPE)",
                                    "agent = TopTapeAgent(_TAPE)\n\n"
                                    "def main():\n"
                                    "    import sys\n"
                                    "    if len(sys.argv) > 1:\n"
                                    "        with open(sys.argv[1]) as f:\n"
                                    "            tape = json.load(f)\n"
                                    "        a = TopTapeAgent(tape)\n"
                                    "        for line in sys.stdin:\n"
                                    "            pass\n"))

print(f"candidate written: {OUT} ({OUT.stat().st_size:,} B)")
