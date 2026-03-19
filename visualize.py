"""
Generates charts and tables from experiment results.
Creates publication-quality figures for the README.
"""

import json
import os
import glob
from datetime import datetime

RESULTS_DIR = "results"

def load_latest_results():
    files = glob.glob(os.path.join(RESULTS_DIR, "experiment_*.json"))
    if not files:
        print("No results found. Run python run_experiment.py first.")
        return None
    latest = max(files)
    with open(latest) as f:
        return json.load(f)

def print_results_table(data):
    stats = data.get("final_stats", {})

    print()
    print("=" * 70)
    print("  TDAD REPLICATION -- RESULTS TABLE")
    print("=" * 70)
    print()
    print(f"  {'Condition':<18} {'Resolution':>12} {'Regression':>12} {'Paper Reg':>12}")
    print(f"  {'---'*5:<18} {'---'*3:>12} {'---'*3:>12} {'---'*3:>12}")

    paper_reg = {
        "baseline":   "6.08%",
        "tdd_prompt": "9.94%",
        "tdad":       "1.82%",
    }

    for condition in ["baseline", "tdd_prompt", "tdad"]:
        if condition in stats:
            s = stats[condition]
            print(f"  {condition.upper():<18} {s['resolution_rate']:>11.1f}% {s['regression_rate']:>11.2f}% {paper_reg.get(condition,'N/A'):>12}")

    print()

    if "baseline" in stats and "tdad" in stats:
        b = stats["baseline"]["regression_rate"]
        t = stats["tdad"]["regression_rate"]
        if b > 0:
            reduction = (b - t) / b * 100
            print(f"  Regression reduction: {reduction:.1f}% (paper: 70%)")

    print()
    print(f"  Timestamp: {data.get('timestamp', 'unknown')}")
    print(f"  Reference: {data.get('paper_reference', 'arXiv:2603.17973')}")
    print()

if __name__ == "__main__":
    data = load_latest_results()
    if data:
        print_results_table(data)
