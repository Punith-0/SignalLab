"""Factory for the optional local dashboard."""
from ._engine import _validate_inputs, simulate
from ._tools import (available_themes, bengaluru_traffic_joke, project_info,
                     trace_to_csv, traffic_presets)


def build_simulator(*, theme: str = "garden", preset: str = "default",
                    p_ns: float | None = None, p_ew: float | None = None, seed: int = 42):
    """Build a Flask dashboard. Call app.run() to start a localhost preview.

    Explicit arrival probabilities override the selected preset's starting values.
    Install the dashboard extra to use this factory.
    """
    presets = traffic_presets()
    themes = available_themes()
    if theme not in themes:
        raise ValueError(f"Choose a theme from: {', '.join(themes)}.")
    if preset not in presets:
        raise ValueError(f"Choose a preset from: {', '.join(presets)}.")
    rates = presets[preset]
    ns, ew, seed = _validate_inputs(rates["p_ns"] if p_ns is None else p_ns,
                                    rates["p_ew"] if p_ew is None else p_ew, seed)
    try:
        from flask import Flask, Response, render_template, request
    except ModuleNotFoundError as error:
        if error.name != "flask":
            raise
        raise RuntimeError('Install the dashboard extra to launch the preview.') from error

    app = Flask(__name__)
    app.config["TRUSTED_HOSTS"] = ["localhost", "127.0.0.1", "[::1]"]

    @app.get("/")
    def dashboard():
        selected_theme = request.args.get("theme", theme)
        selected_preset = request.args.get("preset", preset)
        selected_rates = presets.get(selected_preset, rates)
        entered_ns = request.args.get("p_ns", ns if selected_preset == preset else selected_rates["p_ns"])
        entered_ew = request.args.get("p_ew", ew if selected_preset == preset else selected_rates["p_ew"])
        entered_seed = request.args.get("seed", seed)
        result = None
        error = None
        try:
            if selected_theme not in themes or selected_preset not in presets:
                raise ValueError("Choose a listed theme and traffic preset.")
            result = simulate(entered_ns, entered_ew, int(entered_seed))
            download = request.args.get("download")
            if download in ("fixed", "adaptive"):
                return Response(trace_to_csv(result[download]), mimetype="text/csv", headers={
                    "Content-Disposition": f'attachment; filename="signallab-{download}.csv"',
                })
        except ValueError as failure:
            error = str(failure)
        return render_template("dashboard.html", result=result, error=error,
                               theme=selected_theme if selected_theme in themes else theme,
                               preset=selected_preset, themes=themes, presets=presets,
                               ns=entered_ns, ew=entered_ew, seed=entered_seed,
                               info=project_info(), joke=bengaluru_traffic_joke()), 400 if error else 200

    return app
