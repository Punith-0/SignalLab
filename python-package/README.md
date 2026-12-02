# SignalLab Python

Compare a fixed-time traffic light and a Q-learning traffic light in a simulated intersection. Both controllers receive the same seeded arrivals.

Install the public package with `python -m pip install signallab-rl`. For the dashboard, use `python -m pip install "signallab-rl[dashboard]"`. Install from a local source checkout with `python -m pip install .`. To include the browser dashboard, use `python -m pip install ".[dashboard]"`. The dashboard and simulator run locally.

```python
from signallab_rl import bengaluru_traffic_joke, policy_choice, simulate, traffic_presets

run = simulate(**traffic_presets()["ns_rush"], seed=42)
print(run["summary"])
print(policy_choice(2, 4, green="ew"))
print(bengaluru_traffic_joke())
```

## Run the local dashboard

```python
from signallab_rl import build_simulator

if __name__ == "__main__":
    app = build_simulator(theme="midnight", preset="ew_rush", seed=42)
    app.run(port=8769)
```

Open `http://127.0.0.1:8769/`. The dashboard opens with the selected combination. Change the theme, preset, arrival rates or seed, then choose **Run comparison**. You can download a CSV trace for either controller. The dashboard runs on your computer and requires no account.

Four themes are available: `garden`, `midnight`, `sunset`, and `monochrome`. The six traffic presets are `default`, `balanced`, `ns_rush`, `ew_rush`, `heavy`, and `quiet`. Pass `p_ns=` or `p_ew=` to override either starting probability.

## API reference

| Function | Use |
|---|---|
| `simulate(p_ns, p_ew, seed)` | Run both controllers for 200 steps. Read `summary` for the comparison or `fixed` and `adaptive` for the step-by-step traces. |
| `evaluate(p_ns, p_ew)` | Compare results over 50 matched seeds and report mean and standard deviation. |
| `policy_choice(ns_queue, ew_queue, green=...)` | Read both Q-values and the learned keep or switch request for a given traffic state. |
| `load_q_table()` | Get an independent NumPy copy of the learned table with shape `(5, 5, 2, 2)`. |
| `plot_q_table(table=None, path=None)` | Show all 100 Q-values in four annotated heatmaps with one shared color scale. Pass a path to save the figure as an image. |
| `render_q_table_image(table=None, path=None)` | Create a printable table image with Keep and Switch values side by side for NS green and EW green. |
| `simulate_with_model(model, p_ns=..., p_ew=..., seed=...)` | Compare a fitted estimator against the fixed timer using matched arrivals. Returns the usual two traces and summary. |
| `available_policy_models()` | List the bundled model names, roles, source Q-table fingerprint and agreement across the 50 source states. |
| `load_policy_model(name="q_learning")` | Load a bundled model ready for `predict()` or `simulate_with_model()`, with no local training step. |
| `queue_bin(queue)` | Convert a nonnegative car count to the model's queue-bin index from 0 to 4. |
| `summarize_trace(frames)` | Calculate queue, reward, switch, arrival and departure statistics from a trace. |
| `trace_to_csv(frames)` | Convert a controller trace into a CSV string. |
| `traffic_presets()` | Get six ready-to-use sets of arrival probabilities for `simulate()`. |
| `available_themes()` | List the valid theme names for the dashboard. |
| `bengaluru_traffic_joke(seed=None)` | Get a Bengaluru traffic joke. Pass the same seed to repeat the selection. |
| `project_info()` | Get the project description, author, and GitHub links. |
| `build_simulator(theme=..., preset=..., p_ns=..., p_ew=..., seed=...)` | Create a Flask app that launches the dashboard with `.run()`. |

## How the simulation works

Generate a PNG of the Q-table and display the same figure in a notebook:

```python
from signallab_rl import plot_q_table, render_q_table_image

plot_q_table(path="q-table-heatmap.png")
render_q_table_image(path="q-table.png")
```

## Try a fitted machine-learning model

The original Q-table is the reference. The three bundled estimators were fitted offline from that same table and ship with their learned parameters.

To regenerate the bundled model parameters from the source distribution, install `.[training]` and run `python tools/train_policy_models.py` before building.

| Model | Role | Action agreement across the 50 source states |
|---|---|---:|
| `q_learning` | Look up the original values and choose the higher-scoring action. | 100% |
| `logistic` | Predict the reference action with a simple logistic classifier. | 76% |
| `linear_q` | Approximate the two numeric Q-values with linear regression, then choose the higher value. | 48% |
| `decision_tree` | Reproduce the reference action through splits on queue bins and phase. | 100% |

Agreement is measured across the Q-table states used for fitting. It measures fidelity to the table, including any zero-valued entries, and says nothing by itself about traffic performance. Run the simulator to compare actual queue and reward outcomes.

```python
from signallab_rl import load_policy_model, simulate_with_model

model = load_policy_model("logistic")
run = simulate_with_model(model, p_ns=0.8, p_ew=0.2, seed=42)
print(run["summary"])
```

The `q_learning` and `linear_q` models also provide `predict_q_values(states)`, returning Keep and Switch scores side by side.

You can also supply your own fitted model with a `predict(X)` method. Each feature row contains `[ns_bin, ew_bin, phase]`, and each prediction must be the integer `0` (keep) or `1` (request switch). The original simulation rules still determine whether a requested switch can execute.

This example uses scikit-learn to train a decision tree to imitate the supplied Q-table. Install scikit-learn separately if using this example.

```python
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from signallab_rl import load_q_table, simulate_with_model

table = load_q_table()
states = list(np.ndindex(table.shape[:3]))
actions = [int(table[state].argmax()) for state in states]
model = DecisionTreeClassifier(random_state=42).fit(states, actions)

run = simulate_with_model(model, p_ns=0.8, p_ew=0.2, seed=42)
print(run["summary"])
```

Arrival probabilities range from 0 to 1 per direction per step. The Q-table uses the NS queue bin, EW queue bin, the phase (`0` for NS green or `1` for EW green), and the action (`0` for keep or `1` for request switch). Queue bins represent `0`, `1–2`, `3–5`, `6–9`, and `10+` cars. The simulator may block a switch request during the first three steps of green.

The package ships with SignalLab's supplied Q-table. Its results describe a simulated intersection. See the [SignalLab GitHub repository](https://github.com/Punith-0/SignalLab) for the web project.
