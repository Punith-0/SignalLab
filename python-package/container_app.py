"""Container entry point for the published SignalLab dashboard."""
from signallab_rl import build_simulator

app = build_simulator(theme="garden", preset="balanced")
