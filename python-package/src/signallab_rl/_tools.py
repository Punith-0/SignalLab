"""Public helpers for inspecting and exporting local simulation data."""
import csv
import io
from operator import index
from random import Random

import numpy as np

from . import _engine


_PRESETS = {
    "default": (0.4, 0.2), "balanced": (0.4, 0.4), "ns_rush": (0.8, 0.2),
    "ew_rush": (0.2, 0.8), "heavy": (0.8, 0.8), "quiet": (0.1, 0.1),
}
_THEMES = ("garden", "midnight", "sunset", "monochrome")
_JOKES = (
    "My Bengaluru commute has two speeds: stopped and recalculating.",
    "The Silk Board signal said ‘wait.’ I finished a podcast series.",
    "I gave my Bengaluru cab an ETA. The driver said, ‘Nice, you write fiction.’",
    "Even my coffee got cold waiting for its turn at the Bengaluru signal.",
    "Google Maps gave me three Bengaluru routes. All three recommended patience.",
    "My Bengaluru running app counted my commute as a standing workout.",
)


def queue_bin(queue: int) -> int:
    """Return the model's bin index from 0 to 4 for a nonnegative queue count."""
    try:
        count = index(queue)
    except TypeError:
        raise ValueError("Queue length must be a nonnegative integer.") from None
    if isinstance(queue, (bool, np.bool_)) or count < 0:
        raise ValueError("Queue length must be a nonnegative integer.")
    return _engine._original.Intersection._bin(count)


def load_q_table() -> np.ndarray:
    """Return a copy of the 5 × 5 × 2 × 2 table, indexed by NS, EW, phase and action."""
    table, _ = _engine._model_snapshot()
    return table


def summarize_trace(frames) -> dict:
    """Calculate queue, reward, switch, arrival and departure metrics for a trace."""
    frames = list(frames)
    if not frames:
        raise ValueError("Provide at least one simulation frame.")
    return _engine._summary(frames)


def trace_to_csv(frames) -> str:
    """Return a trace as CSV, with phase coded as 0 (NS) or 1 (EW)."""
    fields = ("t", "phase", "q_ns", "q_ew", "action", "switched", "reward",
              "departures", "switch_blocked")
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(frames)
    return stream.getvalue()


def traffic_presets() -> dict:
    """Return preset names mapped to fresh keyword arguments for simulate()."""
    return {name: {"p_ns": ns, "p_ew": ew} for name, (ns, ew) in _PRESETS.items()}


def available_themes() -> tuple[str, ...]:
    """List theme names accepted by build_simulator()."""
    return _THEMES


def bengaluru_traffic_joke(*, seed: int | None = None) -> str:
    """Return a Bengaluru traffic joke. Supply a seed to repeat the selection."""
    return Random(seed).choice(_JOKES)


def project_info() -> dict:
    """Return project credits, links and a brief description of the model."""
    return {"name": "SignalLab", "author": "Punith Dewangan",
            "github": "https://github.com/Punith-0/SignalLab",
            "github_profile": "https://github.com/Punith-0",
            "description": "A simulated comparison of fixed-time and tabular Q-learning traffic signals."}
