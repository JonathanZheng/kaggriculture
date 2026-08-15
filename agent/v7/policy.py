"""Assembly: observation in, action out.

The try/except is load-bearing. A raised exception forfeits the episode, so
every failure degrades to a legal PASS for every unit.
"""
from .jobs import assign, build_jobs
from .market import build_orders
from .planner import Planner
from .world import World


def _safe_fallback(obs):
    n_hands = 0
    try:
        farms = obs.get("farms") if isinstance(obs, dict) else getattr(obs, "farms", None)
        seat = obs.get("player", 0) if isinstance(obs, dict) else getattr(obs, "player", 0)
        n_hands = len(farms[seat or 0].get("hands") or [])
    except Exception:
        n_hands = 0
    return {"farmer": ["PASS"], "hands": [["PASS"]] * n_hands, "market": []}


class PolicyAgent:
    def __call__(self, obs):
        try:
            world = World(obs)
            planner = Planner(world)
            unit_actions = assign(world, build_jobs(world, planner))
            orders = build_orders(world, planner)
            return {
                "farmer": unit_actions[0] if unit_actions else ["PASS"],
                "hands": unit_actions[1:],
                "market": orders,
            }
        except Exception:
            return _safe_fallback(obs)


_AGENT = PolicyAgent()


def agent(obs):
    return _AGENT(obs)
