"""Run and inspect SignalLab traffic-light simulations."""
from . import _engine
from ._dashboard import build_simulator
from ._engine import simulate
from ._models import available_policy_models, load_policy_model, simulate_with_model
from ._plots import plot_q_table, render_q_table_image
from ._tools import (available_themes, bengaluru_traffic_joke, load_q_table, project_info,
                     queue_bin, summarize_trace, trace_to_csv, traffic_presets)

__all__ = ["simulate", "evaluate", "policy_choice", "load_q_table", "queue_bin",
           "summarize_trace", "trace_to_csv", "traffic_presets", "available_themes",
           "bengaluru_traffic_joke", "project_info", "build_simulator", "plot_q_table",
           "render_q_table_image", "simulate_with_model", "available_policy_models",
           "load_policy_model"]


def evaluate(p_ns: float = 0.4, p_ew: float = 0.2) -> dict:
    """Compare both controllers over the same 50 seeds and summarize variability."""
    return _engine.evaluate_scenarios(p_ns, p_ew)


def policy_choice(ns_queue: int, ew_queue: int, *, green: str) -> dict:
    """Return both Q-values and the learned action for the observed queues.

    ``green`` is ``"ns"`` or ``"ew"``. The action ``"request_switch"`` can
    still be blocked by the simulator's three-step minimum green.
    """
    if green not in ("ns", "ew"):
        raise ValueError('green must be "ns" or "ew".')
    ns_bin, ew_bin = map(queue_bin, (ns_queue, ew_queue))
    table = load_q_table()
    keep, switch = map(float, table[ns_bin, ew_bin, int(green == "ew")])
    return {"action": "request_switch" if switch > keep else "keep",
            "q_keep": keep, "q_switch": switch}
