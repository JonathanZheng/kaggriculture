"""Generate the single-file submission agent/main.py.

main.py = provenance header + route_lib.py source (single source of truth) +
the winning v22 tape embedded as zlib+base85 + the premium-SELL hazard table
(embedded when preemption is enabled). Stdlib-only."""
import argparse
import base64
import json
import pathlib
import zlib

ROOT = pathlib.Path(__file__).parent
TAPE = json.loads((ROOT / "routes" / "v22_route.json").read_text())
BLOB = base64.b85encode(zlib.compress(json.dumps(TAPE).encode(), 9)).decode()
HAZARD = json.loads((ROOT / "routes" / "gold_hazard.json").read_text())
HZ_BLOB = base64.b85encode(zlib.compress(json.dumps(HAZARD).encode(), 9)).decode()

HEADER = '''"""Kaggriculture submission agent — route-replay floor.

Provenance:
- Route: 719-step action tape transcribed from the public "44/46 Strict-Future
  Top-30 | v22 Price Impact" artifact (kaitofukami, kaggle.com/code/kaitofukami/
  44-46-strict-future-top-30-v22-price-impact), itself derived from a recorded
  trajectory of team roma (submission 55299523, episode 90473746, seat 0).
- Wrapper: agent/route_lib.py RouteAgent (weed repair, hand alignment,
  shed-safe SELL clamp, exact-price impact SELL slot ranking, terminal
  liquidation; buy-retry disabled — measured harmful). Behavior verified
  equivalent to the artifact's own wrapper in mirror matches (margin ~0).
- Engine target: kaggle-environments 1.32.4.
"""
'''

LIB = (ROOT / "route_lib.py").read_text()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preempt", action="store_true",
                    help="enable premium-SELL hazard preemption (embeds gold_hazard.json)")
    ap.add_argument("--dayplan", action="store_true",
                    help="enable price-trajectory day-plan shift")
    ap.add_argument("--config", type=str, default=None,
                    help="JSON RouteAgent config (defaults from routes/tuned_config.json "
                         "if present and --preempt given)")
    args = ap.parse_args()

    if args.config:
        config = json.loads(args.config)
    elif (ROOT / "routes" / "tuned_config.json").exists():
        config = json.loads((ROOT / "routes" / "tuned_config.json").read_text())["config"]
    else:
        config = {}
    config.setdefault("impact", True)
    config.setdefault("preempt", args.preempt)
    config.setdefault("dayplan", args.dayplan)
    need_hazard = config.get("preempt") or config.get("dayplan")
    config = {k: v for k, v in config.items() if k != "hazard"}

    hazard_line = (f'_HAZARD = json.loads(zlib.decompress(base64.b85decode("{HZ_BLOB}"))'
                   f'.decode("utf-8"))' if need_hazard else '_HAZARD = {}')
    config_json = json.dumps(config)
    tail = f'''
import base64
import json
import zlib

_ACTIONS = json.loads(zlib.decompress(base64.b85decode("{BLOB}")).decode("utf-8"))
{hazard_line}
_CONFIG = json.loads(r\'\'\'{config_json}\'\'\')
_CONFIG["hazard"] = _HAZARD
_AGENT = RouteAgent(_ACTIONS, **_CONFIG)


def agent(obs):
    return _AGENT(obs)


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
'''
    out = ROOT / "main.py"
    out.write_text(HEADER + LIB + tail)
    print(f"main.py written: {out.stat().st_size:,} bytes "
          f"(preempt={config.get('preempt')}, dayplan={config.get('dayplan')})")
