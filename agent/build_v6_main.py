"""Generate the v6 responsive candidate (single-file, stdlib-only).

candidate_main_v6.py = provenance header + route_lib source + responsive_lib
source (route_lib import stripped — names live in the merged namespace) +
the v22 tape + the premium-SELL hazard table, all embedded.

Also mirrors the file into opponents/ours_v6_responsive_main.py so the pool
and h2h harnesses can load it as a regression opponent.

Run: python3 agent/build_v6_main.py [--no-hazard]
"""
import argparse
import base64
import json
import pathlib
import re
import zlib

ROOT = pathlib.Path(__file__).parent
TAPE = json.loads((ROOT / "routes" / "v22_route.json").read_text())
BLOB = base64.b85encode(zlib.compress(json.dumps(TAPE).encode(), 9)).decode()
HAZARD = json.loads((ROOT / "routes" / "gold_hazard.json").read_text())
HZ_BLOB = base64.b85encode(zlib.compress(json.dumps(HAZARD).encode(), 9)).decode()

HEADER = '''"""Kaggriculture candidate v6 — RESPONSIVE market policy (non-tape).

Provenance:
- Production plan: v22 719-step tape (kaitofukami "44/46 Strict-Future Top-30 |
  v22 Price Impact"; team roma episode 90473746 seat 0).
- Market layer: ResponsiveAgent (agent/responsive_lib.py) — every SELL is a
  forecast-driven decision (exact price function + town consumption + opponent
  sell model observed from market inventory deltas + hazard prior). Built
  2026-08-08 after analysis of 229 ladder replays: the top field runs fixed
  schedules (step-jaccard ~1.0) and does NOT time sells; this agent's edge is
  dump-aware timing + shed-overflow safety + emergency feed insurance.
- Engine target: kaggle-environments 1.32.6.
"""
'''

LIB = (ROOT / "route_lib.py").read_text()
RESP_SRC = (ROOT / "responsive_lib.py").read_text()
# responsive_lib imports names from route_lib at module level; in the merged
# single file those names already exist, so drop the import statement.
RESP_SRC = re.sub(r"from route_lib import \([^)]*\)\n", "", RESP_SRC)

CONFIG = {
    "impact": True,
    "terminal": True,
    "feed_insurance": True,
    "sell_margin": 0.05,
    "sell_horizon": 24,
    "opp_window": 6,
    "opp_dump_units": 10,
    "shift_window": None,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-hazard", action="store_true")
    ap.add_argument("--margin", type=float, default=None)
    ap.add_argument("--shift-window", type=int, default=None)
    ap.add_argument("--tag", type=str, default="v6")
    args = ap.parse_args()
    if args.margin is not None:
        CONFIG["sell_margin"] = args.margin
    if args.shift_window is not None:
        CONFIG["shift_window"] = args.shift_window
    hazard_line = (f'_HAZARD = json.loads(zlib.decompress(base64.b85decode("{HZ_BLOB}"))'
                   f'.decode("utf-8"))' if not args.no_hazard else '_HAZARD = {}')
    config_json = json.dumps(CONFIG)
    tail = f'''
import base64
import json
import zlib

_ACTIONS = json.loads(zlib.decompress(base64.b85decode("{BLOB}")).decode("utf-8"))
{hazard_line}
_CONFIG = json.loads(r\'\'\'{config_json}\'\'\')
_AGENT = ResponsiveAgent(_ACTIONS, hazard=_HAZARD, **_CONFIG)


def agent(obs):
    return _AGENT(obs)


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
'''
    out = ROOT / f"candidate_{args.tag}.py"
    out.write_text(HEADER + LIB + RESP_SRC + tail)
    print(f"{out.name} written: {out.stat().st_size:,} bytes (margin={CONFIG['sell_margin']}, "
          f"shift_window={CONFIG['shift_window']})")
    mirror = ROOT / "opponents" / f"ours_{args.tag}_main.py"
    mirror.write_text(f'"""Regression opponent — {args.tag} responsive market policy (built 2026-08-08)."""\n'
                      + HEADER + LIB + RESP_SRC + tail)
    print(f"mirror: {mirror.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
