"""SignalLab's simulation engine and supplied Q-table, packaged for local use."""
from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path
import threading

import numpy as np

from .original import traffic_rl as _original

ROOT = Path(__file__).resolve().parent
ORIGINAL = ROOT / "original"
DATA = ROOT / "data"
SOURCE_SHA256 = hashlib.sha256((ORIGINAL / "traffic_rl.py").read_bytes()).hexdigest()
_model_lock = threading.RLock()
_agent = None
_metadata = None
_evaluation_cache = {}
_SEED_UNSET = object()

def _validate_inputs(p_ns, p_ew, seed=_SEED_UNSET):
    for name, value in (("p_ns", p_ns), ("p_ew", p_ew)):
        if isinstance(value, bool):
            raise ValueError(f"{name} must be a number between 0 and 1.")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{name} must be a number between 0 and 1.") from None
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(f"{name} must be between 0 and 1.")
    if seed is not _SEED_UNSET:
        if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)):
            raise ValueError("Seed must be a whole number between 0 and 4294967295.")
        if not 0 <= seed <= 2 ** 32 - 1:
            raise ValueError("Seed must be a whole number between 0 and 4294967295.")
    return float(p_ns), float(p_ew), int(seed) if seed is not _SEED_UNSET else None


def _valid_q(table):
    return table.shape == (5, 5, 2, 2) and np.isfinite(table).all()


def _ensure_model():
    """Load a verified local training cache, otherwise the supplied model."""
    global _agent, _metadata
    with _model_lock:
        if _agent is not None:
            return
        table = None
        metadata = None
        try:
            metadata = json.loads((DATA / "training.json").read_text(encoding="utf-8"))
            cached = np.load(DATA / "q_table.npy", allow_pickle=False)
            digest = hashlib.sha256(cached.tobytes()).hexdigest()
            if (metadata.get("source_sha256") == SOURCE_SHA256
                    and metadata.get("q_sha256") == digest
                    and len(metadata.get("returns", [])) == _original.EPISODES
                    and _valid_q(cached)):
                table = cached
        except (OSError, ValueError, TypeError, KeyError):
            pass
        if table is None:
            supplied = ORIGINAL / "q_table.npy"
            if not supplied.exists():
                raise RuntimeError("The bundled SignalLab Q-table is missing. Reinstall the package.")
            table = np.load(supplied, allow_pickle=False)
            if not _valid_q(table):
                raise ValueError("The supplied Q-table must contain 100 finite values with shape (5,5,2,2).")
            metadata = {
                "source": "supplied", "label": "Supplied Q-table; training provenance unavailable",
                "source_sha256": SOURCE_SHA256,
                "q_sha256": hashlib.sha256(table.tobytes()).hexdigest(),
                "returns": [], "episodes": None, "trained_at": None,
                "notes": "The supplied table is used as-is. Its training history is not known or reconstructed.",
            }
        loaded = _original.QAgent()
        loaded.Q = table.copy()
        _agent, _metadata = loaded, metadata


def _model_snapshot():
    _ensure_model()
    with _model_lock:
        return _agent.Q.copy(), copy.deepcopy(_metadata)


def _trace(table, adaptive, p_ns, p_ew, seed, choose_action=None):
    env = _original.Intersection(seed=seed, p_ns=p_ns, p_ew=p_ew)
    state = env.reset()
    frames = []
    done = False
    while not done:
        before = list(env.q)
        phase_before = env.phase
        timer_before = env.t_in_phase
        q_values = table[state].tolist() if table is not None else None
        if adaptive and choose_action is not None:
            action = choose_action(state)
        elif adaptive:
            action = int(np.argmax(table[state]))
        else:
            action = _original.fixed_policy(state, env)
        # A separate generator observes the same two draws without advancing the
        # environment RNG.  Intersection.step remains the sole transition logic.
        observer = np.random.default_rng()
        observer.bit_generator.state = copy.deepcopy(env.rng.bit_generator.state)
        arrivals = [int(observer.random() < probability) for probability in (p_ns, p_ew)]
        next_state, reward, done = env.step(action)
        switched = phase_before != env.phase
        frames.append({
            "t": int(env.t), "phase": int(env.phase), "q_ns": int(env.q[0]),
            "q_ew": int(env.q[1]), "t_in_phase": int(env.t_in_phase),
            "state": list(state), "next_state": list(next_state),
            "action": int(action), "switched": bool(switched), "reward": int(reward),
            "q_values": q_values, "arrivals": arrivals,
            "departures": int(min(before[env.phase], _original.DISCHARGE)),
            "queues_before": before, "phase_before": int(phase_before),
            "timer_before": int(timer_before),
            "switch_blocked": bool(action == 1 and not switched),
        })
        state = next_state
    return frames


def _summary(frames):
    queues = [frame["q_ns"] + frame["q_ew"] for frame in frames]
    return {
        "avg_queue": float(np.mean(queues)), "max_queue": int(max(queues)),
        "return": int(sum(frame["reward"] for frame in frames)),
        "switches": int(sum(frame["switched"] for frame in frames)),
        "arrivals": int(sum(sum(frame["arrivals"]) for frame in frames)),
        "departures": int(sum(frame["departures"] for frame in frames)),
    }


def _gain(fixed, adaptive):
    baseline = fixed["avg_queue"]
    return (baseline - adaptive["avg_queue"]) / baseline * 100 if baseline else None


def simulate(p_ns=_original.P_NS, p_ew=_original.P_EW, seed=42):
    """Return paired 200-step traces from the real original environment."""
    p_ns, p_ew, seed = _validate_inputs(p_ns, p_ew, seed)
    table, metadata = _model_snapshot()
    return _compare(table, metadata["q_sha256"], p_ns, p_ew, seed)


def _compare(table, model_id, p_ns, p_ew, seed, choose_action=None):
    fixed = _trace(table, False, p_ns, p_ew, seed)
    adaptive = _trace(table, True, p_ns, p_ew, seed, choose_action)
    fixed_summary, adaptive_summary = _summary(fixed), _summary(adaptive)
    return {
        "seed": seed, "p_ns": p_ns, "p_ew": p_ew, "steps": _original.STEPS,
        "fixed": fixed, "adaptive": adaptive,
        "summary": {"fixed": fixed_summary, "adaptive": adaptive_summary,
                    "improvement_pct": _gain(fixed_summary, adaptive_summary)},
        "model_id": model_id,
        "note": "Identical seeded arrivals; both controllers use original Intersection.step().",
    }


def evaluate_scenarios(p_ns=_original.P_NS, p_ew=_original.P_EW):
    """Evaluate requested rates over the original 50 seeds; report actual spread."""
    p_ns, p_ew, _ = _validate_inputs(p_ns, p_ew)
    table, metadata = _model_snapshot()
    cache_key = (metadata["q_sha256"], p_ns, p_ew)
    with _model_lock:
        cached = _evaluation_cache.get(cache_key)
        if cached is not None:
            return copy.deepcopy(cached)
    learned = _original.QAgent()
    learned.Q = table
    metrics = {}
    for name, policy in (("fixed", _original.fixed_policy),
                         ("adaptive", _original.greedy_policy(learned))):
        episodes = []
        for seed in range(50000, 50000 + _original.EVAL_EPISODES):
            history = _original.run_episode(policy, seed, p_ns, p_ew)
            queues = [ns + ew for _, ns, ew in history]
            switches = sum(history[i][0] != history[i - 1][0] for i in range(1, len(history)))
            episodes.append({"avg_queue": float(np.mean(queues)), "max_queue": max(queues),
                             "return": -sum(queues) - switches, "switches": switches})
        metrics[name] = {}
        for key in ("avg_queue", "max_queue", "return", "switches"):
            values = [episode[key] for episode in episodes]
            metrics[name][key] = float(np.mean(values))
            metrics[name][key + "_std"] = float(np.std(values, ddof=0))
    improvement = _gain(metrics["fixed"], metrics["adaptive"])
    result = {
        "p_ns": p_ns, "p_ew": p_ew, "episodes": _original.EVAL_EPISODES,
        "seed_start": 50000, "seed_end": 50000 + _original.EVAL_EPISODES - 1,
        **metrics, "improvement_pct": improvement,
        "summary": {**metrics, "improvement_pct": improvement},
        "model_id": metadata["q_sha256"],
        "metric_notes": {
            "std": "Population standard deviation across 50 episode metrics (ddof=0).",
            "max_queue": "Mean of each episode's maximum total queue; not a worst-ever maximum.",
            "return": "Episode reward = negative sum of post-step queue lengths minus executed switches.",
            "improvement_pct": "Percent reduction in mean queue relative to fixed timer; null if baseline is zero.",
            "fairness": "Matched seeds 50000–50049 give both controllers identical arrival streams.",
        },
    }
    with _model_lock:
        # Keep the cache bounded if sliders send many evaluation requests.
        if len(_evaluation_cache) >= 32:
            _evaluation_cache.clear()
        _evaluation_cache[cache_key] = copy.deepcopy(result)
    return result


