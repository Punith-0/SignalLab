"""Notebook-ready plots of learned SignalLab values."""
import numpy as np

from ._engine import _original
from ._tools import load_q_table


def _table_values(table):
    if table is None:
        return load_q_table()
    values = np.asarray(table)
    if (values.shape != (5, 5, 2, 2) or values.dtype.kind not in "iuf"
            or not np.isfinite(values).all()):
        raise ValueError("Expected a real, finite Q-table with shape (5, 5, 2, 2).")
    return values


def _value_text(value):
    return f"{value:.2g}" if abs(value) >= 1000 else f"{value:.2f}"


def plot_q_table(table=None, *, path=None):
    """Return four Q-value heatmaps. Pass a path to also save an image."""
    from matplotlib import pyplot as plt

    values = _table_values(table)
    low, high = float(values.min()), float(values.max())
    figure, axes = plt.subplots(2, 2, figsize=(9, 8), layout="constrained", sharex=True, sharey=True)
    figure.suptitle("SignalLab Q-table", fontsize=17, fontweight="bold")
    figure.supxlabel("East–West queue (cars)")
    figure.supylabel("North–South queue (cars)")
    for phase, phase_label in enumerate(("NS green", "EW green")):
        for action, action_label in enumerate(("Keep", "Request switch")):
            axis = axes[phase, action]
            matrix = values[:, :, phase, action]
            heatmap = axis.imshow(matrix, cmap="viridis", vmin=low, vmax=high)
            axis.set_title(f"{phase_label} · {action_label}")
            axis.set_xticks(range(5), _original.BIN_NAMES)
            axis.set_yticks(range(5), _original.BIN_NAMES)
            for ns, ew in np.ndindex(matrix.shape):
                value = matrix[ns, ew]
                red, green, blue, _ = heatmap.cmap(heatmap.norm(value))
                brightness = 0.299 * red + 0.587 * green + 0.114 * blue
                axis.text(ew, ns, _value_text(value),
                          ha="center", va="center", color="#111" if brightness > 0.58 else "white",
                          fontsize=9)
    figure.colorbar(heatmap, ax=axes, label="Q-value", shrink=0.83)
    if path is not None:
        figure.savefig(path, dpi=180)
    return figure


def render_q_table_image(table=None, *, path=None):
    """Return a plain, printable Q-table figure with Keep and Switch side by side."""
    from matplotlib import pyplot as plt

    values = _table_values(table)
    figure, axes = plt.subplots(2, 1, figsize=(13, 6.5), layout="constrained")
    figure.suptitle("SignalLab Q-table", fontsize=18, fontweight="bold")
    bins = _original.BIN_NAMES
    headers = [f"EW {bucket}\n{action}" for bucket in bins for action in ("Keep", "Switch")]
    for phase, axis in enumerate(axes):
        axis.set_title(("NS green", "EW green")[phase], loc="left", fontweight="bold")
        axis.set_axis_off()
        matrix = [_value_text(value) for value in values[:, :, phase, :].reshape(-1)]
        rows = [[f"NS {bucket}", *matrix[i * 10:(i + 1) * 10]] for i, bucket in enumerate(bins)]
        grid = axis.table(cellText=rows, colLabels=["Queue", *headers],
                          cellLoc="center", bbox=(0, 0.05, 1, 0.85))
        grid.auto_set_font_size(False)
        grid.set_fontsize(9)
        for (row, column), cell in grid.get_celld().items():
            cell.set_facecolor("white")
            cell.set_edgecolor("#cbd5d1")
            if row == 0 or column == 0:
                cell.set_facecolor("#eef4f0")
                cell.set_text_props(weight="bold", color="#163628")
    if path is not None:
        figure.savefig(path, dpi=180)
    return figure
