"""Generate the single-file submission agent/main.py.

main.py = provenance header + route_lib.py source (single source of truth) +
the winning v22 tape embedded as zlib+base85. Stdlib-only."""
import base64
import json
import pathlib
import zlib

ROOT = pathlib.Path(__file__).parent
TAPE = json.loads((ROOT / "routes" / "v22_route.json").read_text())
BLOB = base64.b85encode(zlib.compress(json.dumps(TAPE).encode(), 9)).decode()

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

TAIL = f'''
import base64
import json
import zlib

_ACTIONS = json.loads(zlib.decompress(base64.b85decode("{BLOB}")).decode("utf-8"))
_AGENT = RouteAgent(_ACTIONS, impact=True)


def agent(obs):
    return _AGENT(obs)


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
'''

out = ROOT / "main.py"
out.write_text(HEADER + LIB + TAIL)
print(f"main.py written: {out.stat().st_size:,} bytes")
