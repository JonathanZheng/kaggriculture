"""Snapshot the 3 shipped agent versions as regression opponents.

Each is the exact `agent/main.py` from the git commit that built the
submission. Saved into agent/opponents/ as `ours_vN_*_main.py` with the
standard agent() entrypoint so extended_pool's live_descriptors picks them
up automatically. Run: python3 agent/snapshot_agents.py
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "opponents"

VERSIONS = [
    {
        "commit": "6fdd610", "file": "ours_v1_floor_main.py",
        "submission": "55327558", "ladder": "2063.2",
        "header": (
            "v1 floor (submission 55327558, ladder 2063.2): v22 tape + "
            "RouteAgent (impact on, exact two-sided price)."
        ),
    },
    {
        "commit": "3df890e", "file": "ours_v2_preempt_dayplan_main.py",
        "submission": "55331960", "ladder": "2710.2",
        "header": (
            "v2 preempt+dayplan (submission 55331960, ladder 2710.2): v22 tape "
            "+ tuned hazard preemption + day-plan shift, OLD Aug-6 hazard table."
        ),
    },
    {
        "commit": "a8cd141", "file": "ours_v3_fresh_hazard_main.py",
        "submission": "55340398", "ladder": "PENDING",
        "header": (
            "v3 fresh 1.32.6 (submission 55340398, ladder PENDING): v22 tape + "
            "tuned preemption + day-plan shift, FRESH Aug-8 hazard table."
        ),
    },
]


def main():
    OUT.mkdir(exist_ok=True)
    for v in VERSIONS:
        blob = subprocess.run(
            ["git", "show", f"{v['commit']}:agent/main.py"],
            capture_output=True, text=True, check=True, cwd=ROOT,
        ).stdout
        banner = f'"""Regression opponent — {v["header"]}\n"""\n\n'
        out = OUT / v["file"]
        out.write_text(banner + blob)
        print(f"saved {out.name} ({out.stat().st_size:,} bytes) "
              f"<- {v['commit']} ({v['submission']})")


if __name__ == "__main__":
    main()
