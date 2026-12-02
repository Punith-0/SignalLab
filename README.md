<p align="center">
  <img src="docs/assets/signallab-logo.png" width="760" alt="SignalLab · Traffic Control Studio">
</p>

# SignalLab

**Run the same traffic through a fixed timer and a Q-learning controller. Then inspect the decisions behind the queues.**

Built by [Punith Dewangan](https://github.com/Punith-0) as an interactive traffic simulation and a reusable Python package.

[**Open the live studio**](https://punith030.pythonanywhere.com/) · [**Install from PyPI**](https://pypi.org/project/signallab-rl/) · [**Python API**](python-package/README.md) · [**Web releases**](https://github.com/Punith-0/SignalLab/releases)

## Try it in Python

```bash
python -m pip install signallab-rl
```

```python
from signallab_rl import policy_choice, simulate, traffic_presets

run = simulate(**traffic_presets()["ns_rush"], seed=42)
print(run["summary"])
print(policy_choice(2, 4, green="ew"))
```

The two controllers receive the same seeded arrivals. A run returns both 200-step traces, with queue counts, requested actions, executed switches, and rewards. `evaluate()` compares the controllers over 50 matched seeds.

From this repository, run the [quickstart example](python-package/examples/quickstart.py) to check matched arrivals, inspect a decision, and compare all four bundled controllers.

```bash
python python-package/examples/quickstart.py
```

Read the [full API guide](python-package/README.md) on GitHub, or open that Markdown file in VS Code and press `Ctrl+Shift+V` for the preview.

| Explore | Where to start |
| --- | --- |
| **Replay traffic or export it** | `simulate()`, `summarize_trace()`, `trace_to_csv()` |
| **Inspect the learned policy** | `policy_choice()`, `load_q_table()`, `plot_q_table()`, `render_q_table_image()` |
| **Compare model choices** | `load_policy_model()` loads the original Q-learning policy or a fitted logistic, linear-Q, or decision-tree model. `simulate_with_model()` runs it against the fixed timer. |
| **Launch a local dashboard** | Install the dashboard extra and call `build_simulator()`. Pick a theme and preset, chart queues, and download either trace. |

<details>
<summary><strong>Launch the local Python dashboard</strong></summary>

```bash
python -m pip install "signallab-rl[dashboard]"
```

```python
from signallab_rl import build_simulator

app = build_simulator(theme="midnight", preset="ew_rush", seed=42)
app.run(port=8769)
```

Open [localhost:8769](http://127.0.0.1:8769/). The dashboard offers four themes, six presets, and custom arrival rates. The package runs locally without a SignalLab account.

</details>

### Run the dashboard with Docker

The [GitHub Packages image](https://github.com/Punith-0/SignalLab/pkgs/container/signallab-dashboard) bundles the Python dashboard and its dependencies. Sign in to `ghcr.io` with an account that has package access, then run:

```bash
docker run --rm -p 127.0.0.1:8769:8769 ghcr.io/punith-0/signallab-dashboard:0.2.0
```

Open [localhost:8769](http://127.0.0.1:8769/).

## Inside the live studio

- **Live lab** lets you pause, scrub, and step through both controllers while their queue counts change.
- **How it learns** and the **Decision sandbox** show the state, action, reward, and Q-update behind a signal decision.
- **Code explorer** connects the Python source to the simulated steps. **Scenario arena** compares traffic patterns across matched seeds.
- **Practice quiz**, **glossary**, and **presenter mode** support a classroom walkthrough. The studio can be installed from its welcome screen on supported browsers.

Visitors enter with a name and Google reCAPTCHA. The separate admin portal uses email OTP.

## Read the Q-table

The model observes the **North–South queue bin**, **East–West queue bin**, and **current green phase**. Each of those 50 states has a **Keep** and a **Request switch** value. Higher values win, and the simulator can block a switch until the minimum green time is reached.

<p align="center">
  <img src="docs/assets/q-table.png" width="740" alt="Four heatmaps showing the bundled Keep and Request switch Q-values for North–South and East–West green">
</p>

For example, with **NS 1–2 cars**, **EW 3–5 cars**, and **EW green**, the bundled table scores Keep at **−24.107** and Request switch at **−24.254**. The learned policy keeps EW green. Zero entries can be unvisited states, so read the reported scores in context.

SignalLab is an educational simulation of one intersection. Its results describe the model and chosen scenarios. The fitted estimators imitate the bundled Q-table, and their agreement with it is separate from measured queue performance.

## Work on the project

| Path | Contents |
| --- | --- |
| [`python-package/`](python-package/) | Source for `signallab-rl`, bundled model parameters, dashboard template, and the full API guide. |
| [`engine.py`](engine.py) and [`original/`](original/) | Web simulation engine and preserved training code. |
| [`server.py`](server.py) and [`static/`](static/) | Flask web app, simulation studio, and separate admin portal. |
| [Presenter guide](PRESENTER_GUIDE.md) and [deployment guide](DEPLOY-PYTHONANYWHERE.md) | Demo walkthrough and hosting configuration. |

To run the full web studio on Windows, use Python 3.12 or newer and launch `START-SIGNALLAB.cmd`. Open [localhost:8765](http://127.0.0.1:8765/). The launcher also supports local demo OTP for admin testing. The Python distribution and web app have independent version numbers.

**License** · [MIT](LICENSE)
