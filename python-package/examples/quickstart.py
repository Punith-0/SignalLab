"""Try the published package with: python quickstart.py"""
from signallab_rl import load_policy_model, policy_choice, simulate, simulate_with_model, traffic_presets


def main():
    traffic = traffic_presets()["ns_rush"]
    run = simulate(**traffic, seed=42)
    assert len(run["fixed"]) == len(run["adaptive"]) == 200
    assert [step["arrivals"] for step in run["fixed"]] == [step["arrivals"] for step in run["adaptive"]]

    decision = policy_choice(2, 4, green="ew")
    assert decision["action"] == "keep"
    print(f"EW green with 2 NS cars and 4 EW cars: {decision}")

    print(f"Fixed timer: {run['summary']['fixed']['avg_queue']:.2f} cars waiting on average")
    for name in ("q_learning", "decision_tree", "linear_q", "logistic"):
        model_run = simulate_with_model(load_policy_model(name), **traffic, seed=42)
        print(f"{name}: {model_run['summary']['adaptive']['avg_queue']:.2f} cars waiting on average")

    print("Quick checks passed.")


if __name__ == "__main__":
    main()
