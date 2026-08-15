"""v8 policy: the adaptive agent entrypoint.

Stateful: the sticky-target assigner persists across turns (the scheduler
state that makes production efficiency possible). The try/except degrades
every failure to legal PASS actions.
"""
from ..v7.world import World
from .jobs import PatchScheduler
from .market import build_orders
from .planner import Planner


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
    def __init__(self):
        self.assigner = PatchScheduler()

    def __call__(self, obs):
        try:
            world = World(obs)
            planner = Planner(world)
            unit_actions = self.assigner.assign(world, planner,
                                                len(world.unit_positions))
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


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
