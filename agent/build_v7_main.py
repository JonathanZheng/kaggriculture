"""Concatenate agent/v7/ into a single stdlib-only submission file.

Writes agent/candidate_v7.py, copies it to agent/main.py for submission, and
mirrors it into agent/opponents/ours_v7_main.py so the h2h harnesses can load
it as a regression opponent.

Run: python3 agent/build_v7_main.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
V7 = ROOT / "v7"
ORDER = ["constants", "economy", "world", "meta", "planner", "jobs", "market", "policy"]

HEADER = '''"""Kaggriculture v7 - value-driven policy agent (no tape).

Built 2026-08-15 for kaggle-environments 1.32.7.

Premise: 1.32.7 moved carrot, tomato and egg onto a `hinge` scarcity curve, and
the field has not adapted. Measured across 27 live 1.32.7 top-team games, the
town leaves a median $43,099 in those three markets while the top teams earn
$76 a game from them. This agent scores every crop and animal in dollars per
tile per day against live prices, and sells each item at the rate the town
drains it so the price never leaves its scarcity peak.
"""
'''

# Concatenation puts every name in one namespace, so the relative imports that
# make the modules work as a package have to go.
IMPORT_RE = re.compile(r"^from \.[a-z_]* import \([^)]*\)\n|^from \.[a-z_]* import .*\n",
                       re.MULTILINE)


def main():
    parts = [HEADER]
    for name in ORDER:
        src = (V7 / f"{name}.py").read_text()
        src = IMPORT_RE.sub("", src)
        parts.append(f"\n# {'=' * 70}\n# {name}.py\n# {'=' * 70}\n")
        parts.append(src)
    parts.append('\n\ndef _kaggle_submission_entrypoint(obs):\n    return agent(obs)\n')
    out = "".join(parts)

    candidate = ROOT / "candidate_v7.py"
    candidate.write_text(out)
    (ROOT / "main.py").write_text(out)
    mirror = ROOT / "opponents" / "ours_v7_main.py"
    mirror.parent.mkdir(exist_ok=True)
    mirror.write_text(out)
    print(f"candidate_v7.py written: {candidate.stat().st_size:,} bytes")
    print("copied to agent/main.py and agent/opponents/ours_v7_main.py")


if __name__ == "__main__":
    main()
