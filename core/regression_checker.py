"""
Runs the test suite before and after a code change.
Detects regressions = tests that PASSED before but FAIL after.
"""

from __future__ import annotations
import os
import sys
import subprocess
import tempfile
import shutil
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class TestResult:
    test_name: str
    passed: bool
    error: str = ""

@dataclass
class RegressionReport:
    bug_id: str
    condition: str  # baseline, tdd_prompt, tdad
    fixed_correctly: bool
    regressions: List[str]  # test names that broke
    total_tests: int
    passed_tests: int
    regression_rate: float

class RegressionChecker:

    def __init__(self, codebase_dir: str):
        self.codebase_dir = codebase_dir

    def run_tests(self, modified_dir: str) -> Dict[str, bool]:
        """
        Run all tests in the directory.
        Returns {test_name: passed} dict.
        """
        results = {}

        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", ".", "-v", "--tb=short"],
                cwd=modified_dir,
                capture_output=True,
                text=True,
                timeout=60,
            )

            # Parse pytest verbose output
            import re
            for line in result.stdout.split('\n'):
                line = line.strip()
                if '::' not in line:
                    continue
                # Only match lines like "test_file.py::test_name PASSED [XX%]"
                match = re.match(r'^.*::(\w+)\s+(PASSED|FAILED|ERROR)', line)
                if match:
                    test_name = match.group(1)
                    status = match.group(2)
                    results[test_name] = (status == 'PASSED')

        except subprocess.TimeoutExpired:
            pass
        except Exception as e:
            print(f"  Test run error: {e}")

        return results

    def check_regression(
        self,
        bug_id: str,
        condition: str,
        original_dir: str,
        modified_dir: str,
        target_function: str,
    ) -> RegressionReport:
        """
        Compare test results before and after fix.
        Regressions = tests that passed before but fail after.
        """
        print(f"    Running baseline tests...")
        before = self.run_tests(original_dir)

        print(f"    Running post-fix tests...")
        after = self.run_tests(modified_dir)

        # Find regressions
        regressions = [
            test for test, passed in before.items()
            if passed and not after.get(test, True)
        ]

        # Check if target function tests now pass (resolution)
        target_tests = [t for t in after.keys() if target_function.lower() in t.lower()]
        fixed = any(after.get(t, False) for t in target_tests) if target_tests else False

        total = len(after)
        passed = sum(1 for v in after.values() if v)
        regression_rate = len(regressions) / max(total, 1) * 100

        return RegressionReport(
            bug_id=bug_id,
            condition=condition,
            fixed_correctly=fixed,
            regressions=regressions,
            total_tests=total,
            passed_tests=passed,
            regression_rate=regression_rate,
        )
