"""Adapters for estimators with a scikit-learn-style predict method."""
from importlib.resources import files
import json
from operator import index

import numpy as np

from ._engine import _compare, _validate_inputs


_ROLES = {
    "q_learning": "Use the original Q-values directly as the reference policy.",
    "logistic": "Predict the keep or switch label with a simple linear decision boundary.",
    "linear_q": "Approximate both Q-values with linear regression, then select the larger one.",
    "decision_tree": "Reproduce the Q-table's decisions through splits on queue bins and phase.",
}


def _trained_parameters():
    return json.loads(files(__package__).joinpath("policy_models.json").read_text(encoding="utf-8"))


def available_policy_models() -> dict:
    """List model roles and action agreement across the 50 source states."""
    fit = _trained_parameters()
    return {name: {"role": role, "source_states": fit["states"],
                   "q_table_sha256": fit["q_table_sha256"],
                   "agreement": 1.0 if name == "q_learning" else fit["models"][name]["agreement"]}
            for name, role in _ROLES.items()}


class _PolicyModel:
    def __init__(self, name, parameters, table=None):
        self.name = name
        self._parameters = parameters
        self._table = table

    @staticmethod
    def _states(features):
        states = np.asarray(features)
        if (states.ndim != 2 or states.shape[1] != 3 or states.dtype.kind not in "iu"
                or np.any(states < 0) or np.any(states >= (5, 5, 2))):
            raise ValueError("Use rows of integer NS and EW bins (0–4) and phase (0–1).")
        return states

    def predict_q_values(self, features):
        """Return [keep, switch] Q-values for the reference and linear Q models."""
        states = self._states(features)
        if self.name == "q_learning":
            return self._table[tuple(states.T)]
        if self.name == "linear_q":
            p = self._parameters
            return states @ np.asarray(p["coefficients"]).T + p["intercept"]
        raise ValueError(f"{self.name} predicts action labels only.")

    def predict(self, features):
        """Return integer actions for one or more encoded traffic states."""
        if self.name in ("q_learning", "linear_q"):
            return self.predict_q_values(features).argmax(axis=1)
        states = self._states(features)
        p = self._parameters
        if self.name == "logistic":
            return (states @ np.asarray(p["coefficients"]) + p["intercept"] > 0).astype(int)
        actions = []
        for state in states:
            node = 0
            while p["left"][node] != -1:
                branch = "left" if state[p["feature"][node]] <= p["threshold"][node] else "right"
                node = p[branch][node]
            actions.append(p["label"][node])
        return np.asarray(actions, dtype=int)


def load_policy_model(name: str = "q_learning"):
    """Load a bundled, ready-to-predict model derived from the supplied Q-table."""
    if name not in _ROLES:
        raise ValueError(f"Choose a policy model from: {', '.join(_ROLES)}.")
    if name == "q_learning":
        from ._tools import load_q_table

        return _PolicyModel(name, None, load_q_table())
    return _PolicyModel(name, _trained_parameters()["models"][name])


def simulate_with_model(model, *, p_ns=0.4, p_ew=0.2, seed=42):
    """Compare a fitted estimator to the fixed timer on matched arrivals.

    The model receives a single row [NS queue bin, EW queue bin, phase] and
    must return one integer label, 0 for keep or 1 for request switch.
    The normal simulation trace is returned, with ``q_values`` set to ``None``.
    """
    predict = getattr(model, "predict", None)
    if not callable(predict):
        raise TypeError("Pass a fitted model with a callable predict method.")
    p_ns, p_ew, seed = _validate_inputs(p_ns, p_ew, seed)

    def choose_action(state):
        prediction = np.asarray(predict(np.asarray([state], dtype=int)))
        if prediction.shape != (1,):
            raise ValueError("Model predict() must return exactly one action label for each state.")
        label = prediction[0]
        try:
            action = index(label)
        except TypeError:
            raise ValueError("Model actions must be integers: 0 (keep) or 1 (request switch).") from None
        if isinstance(label, (bool, np.bool_)) or action not in (0, 1):
            raise ValueError("Model actions must be integers: 0 (keep) or 1 (request switch).")
        return action

    model_type = type(model)
    model_id = model.name if isinstance(model, _PolicyModel) else f"{model_type.__module__}.{model_type.__qualname__}"
    return _compare(None, model_id,
                    p_ns, p_ew, seed, choose_action)
