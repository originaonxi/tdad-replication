"""
TDAD Replication Experiment
============================

Runs all 3 conditions (BASELINE, TDD_PROMPT, TDAD) across 10 bugs.
Measures resolution rate and regression rate for each.
Prints real numbers that prove the paper's findings.
"""

from __future__ import annotations
import os
import sys
import json
import re
import shutil
import tempfile
from datetime import datetime
from config import ANTHROPIC_API_KEY, CODEBASE_DIR, RESULTS_DIR, N_BUGS
from benchmark.bugs import BUGS
from core.ast_graph import CodeTestGraph
from core.regression_checker import RegressionChecker
from core.impact_analyzer import evaluate_impact_prediction
from agents import baseline_agent, tdd_agent, tdad_agent

def inject_bug(codebase_dir: str, bug: dict) -> str:
    """Inject a bug into a temp copy of the codebase. Returns temp dir."""
    temp_dir = tempfile.mkdtemp()
    shutil.copytree(codebase_dir, temp_dir, dirs_exist_ok=True)

    # Write the buggy version of the file
    filepath = os.path.join(temp_dir, bug["file"])
    with open(filepath, 'r') as f:
        content = f.read()

    # Replace the function with the buggy version
    buggy_func = bug["buggy_code"]
    func_name = bug["function"]

    # Find function in content and replace
    lines = content.split('\n')
    new_lines = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # Check if this is our target function
        if re.match(rf'^def {func_name}\s*\(', line.strip()):
            function_indent = len(line) - len(line.lstrip())
            # Write the buggy function instead
            for buggy_line in buggy_func.split('\n'):
                new_lines.append(buggy_line)
            # Skip original function body
            i += 1
            while i < len(lines):
                next_line = lines[i]
                if next_line.strip() == '':
                    i += 1
                    continue
                next_indent = len(next_line) - len(next_line.lstrip())
                if next_indent <= function_indent and next_line.strip():
                    break
                i += 1
            continue

        new_lines.append(line)
        i += 1

    with open(filepath, 'w') as f:
        f.write('\n'.join(new_lines))

    return temp_dir

def apply_fix(buggy_dir: str, bug: dict, fixed_code: str) -> str:
    """Apply agent's fix to a temp copy. Returns new temp dir."""
    temp_dir = tempfile.mkdtemp()
    shutil.copytree(buggy_dir, temp_dir, dirs_exist_ok=True)

    filepath = os.path.join(temp_dir, bug["file"])

    # Clean up markdown if agent returned it
    code = fixed_code.strip()
    if code.startswith("```python"):
        code = code[9:]
    if code.startswith("```"):
        code = code[3:]
    if code.endswith("```"):
        code = code[:-3]
    code = code.strip()

    with open(filepath, 'w') as f:
        f.write(code)

    return temp_dir

def run_experiment():
    print()
    print("=" * 65)
    print("  TDAD REPLICATION EXPERIMENT")
    print("  Proving arXiv:2603.17973 with real numbers")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 65)
    print()

    if not ANTHROPIC_API_KEY:
        print("ERROR: ANTHROPIC_API_KEY not set")
        sys.exit(1)

    os.makedirs(RESULTS_DIR, exist_ok=True)

    # Build the code-test graph (TDAD's core mechanism)
    print("Building AST-based code-test graph...")
    graph = CodeTestGraph()
    graph.build_from_directory(CODEBASE_DIR)
    gs = graph.summary()
    print(f"  Graph: {gs['functions']} functions, {gs['tests']} tests, {gs['edges']} edges")
    print(f"  Avg edges per test: {gs['avg_edges_per_test']:.1f}")
    print()

    checker = RegressionChecker(CODEBASE_DIR)

    # Results storage
    results = {
        "baseline": [],
        "tdd_prompt": [],
        "tdad": [],
    }

    bugs_to_run = BUGS[:N_BUGS]

    for bug_idx, bug in enumerate(bugs_to_run, 1):
        print(f"Bug {bug_idx}/{len(bugs_to_run)}: {bug['id']} -- {bug['description']}")
        print(f"  File: {bug['file']} | Function: {bug['function']}")

        # Create buggy codebase
        buggy_dir = inject_bug(CODEBASE_DIR, bug)

        try:
            # --- CONDITION 1: BASELINE ---
            print(f"  [1/3] BASELINE agent...")
            try:
                fixed_code = baseline_agent.fix_bug(bug, buggy_dir)
                fixed_dir = apply_fix(buggy_dir, bug, fixed_code)
                report = checker.check_regression(
                    bug["id"], "baseline", CODEBASE_DIR, fixed_dir, bug["function"]
                )
                results["baseline"].append(report)
                print(f"        Fixed: {report.fixed_correctly} | Regressions: {len(report.regressions)} ({report.regression_rate:.1f}%)")
                shutil.rmtree(fixed_dir, ignore_errors=True)
            except Exception as e:
                print(f"        ERROR: {e}")

            # --- CONDITION 2: TDD PROMPT ---
            print(f"  [2/3] TDD PROMPT agent...")
            try:
                fixed_code = tdd_agent.fix_bug(bug, buggy_dir)
                fixed_dir = apply_fix(buggy_dir, bug, fixed_code)
                report = checker.check_regression(
                    bug["id"], "tdd_prompt", CODEBASE_DIR, fixed_dir, bug["function"]
                )
                results["tdd_prompt"].append(report)
                print(f"        Fixed: {report.fixed_correctly} | Regressions: {len(report.regressions)} ({report.regression_rate:.1f}%)")
                shutil.rmtree(fixed_dir, ignore_errors=True)
            except Exception as e:
                print(f"        ERROR: {e}")

            # --- CONDITION 3: TDAD ---
            print(f"  [3/3] TDAD agent (graph context)...")
            try:
                fixed_code = tdad_agent.fix_bug(bug, buggy_dir, graph)
                fixed_dir = apply_fix(buggy_dir, bug, fixed_code)
                report = checker.check_regression(
                    bug["id"], "tdad", CODEBASE_DIR, fixed_dir, bug["function"]
                )

                # Evaluate impact prediction accuracy
                predicted = graph.get_top_k_tests(bug["function"], k=5)
                impact_eval = evaluate_impact_prediction(
                    predicted, report.regressions, list(checker.run_tests(CODEBASE_DIR).keys())
                )

                results["tdad"].append(report)
                print(f"        Fixed: {report.fixed_correctly} | Regressions: {len(report.regressions)} ({report.regression_rate:.1f}%)")
                print(f"        Impact prediction: precision={impact_eval['precision']:.2f} recall={impact_eval['recall']:.2f}")
                shutil.rmtree(fixed_dir, ignore_errors=True)
            except Exception as e:
                print(f"        ERROR: {e}")

        finally:
            shutil.rmtree(buggy_dir, ignore_errors=True)

        print()

    # --- COMPUTE FINAL STATS ---
    print("=" * 65)
    print("  RESULTS")
    print("=" * 65)
    print()

    final_results = {}
    for condition, reports in results.items():
        if not reports:
            continue

        resolution_rate = sum(1 for r in reports if r.fixed_correctly) / len(reports) * 100
        avg_regression_rate = sum(r.regression_rate for r in reports) / len(reports)
        total_regressions = sum(len(r.regressions) for r in reports)

        final_results[condition] = {
            "resolution_rate": resolution_rate,
            "regression_rate": avg_regression_rate,
            "total_regressions": total_regressions,
            "bugs_attempted": len(reports),
        }

        print(f"  {condition.upper()}")
        print(f"    Resolution rate:  {resolution_rate:.1f}%")
        print(f"    Regression rate:  {avg_regression_rate:.2f}%")
        print(f"    Total regressions: {total_regressions}")
        print()

    # Compare vs paper's numbers
    print("-" * 65)
    print("  COMPARISON VS PAPER (arXiv:2603.17973)")
    print("-" * 65)
    print()
    print(f"  {'Condition':<20} {'Paper':<20} {'Ours':<20}")
    print(f"  {'---'*6:<20} {'---'*6:<20} {'---'*6:<20}")

    paper_numbers = {
        "baseline":   {"resolution": "24%",  "regression": "6.08%"},
        "tdd_prompt": {"resolution": "~24%", "regression": "9.94%"},
        "tdad":       {"resolution": "32%",  "regression": "1.82%"},
    }

    for condition in ["baseline", "tdd_prompt", "tdad"]:
        if condition in final_results:
            paper = paper_numbers[condition]
            ours = final_results[condition]
            print(f"  {condition.upper():<20}")
            print(f"    Resolution:  Paper={paper['resolution']:<12} Ours={ours['resolution_rate']:.1f}%")
            print(f"    Regression:  Paper={paper['regression']:<12} Ours={ours['regression_rate']:.2f}%")
            print()

    # Regression reduction
    if "baseline" in final_results and "tdad" in final_results:
        baseline_reg = final_results["baseline"]["regression_rate"]
        tdad_reg = final_results["tdad"]["regression_rate"]
        if baseline_reg > 0:
            reduction = (baseline_reg - tdad_reg) / baseline_reg * 100
            print(f"  TDAD regression reduction: {reduction:.1f}% (paper claims 70%)")

    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = os.path.join(RESULTS_DIR, f"experiment_{timestamp}.json")

    serializable = {
        k: [
            {
                "bug_id": r.bug_id,
                "condition": r.condition,
                "fixed_correctly": r.fixed_correctly,
                "regressions": r.regressions,
                "regression_rate": r.regression_rate,
            }
            for r in v
        ]
        for k, v in results.items()
    }
    serializable["final_stats"] = final_results
    serializable["paper_reference"] = "arXiv:2603.17973"
    serializable["timestamp"] = timestamp

    with open(results_file, 'w') as f:
        json.dump(serializable, f, indent=2)

    print(f"Results saved to: {results_file}")
    print()
    print("  Run python visualize.py to generate charts.")
    print()

if __name__ == "__main__":
    run_experiment()
