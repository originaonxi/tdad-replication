"""
Builds the AST-based code-test graph.
This is the heart of TDAD -- the graph that maps
functions to their tests with weighted edges.

Node types:
- FunctionNode: a function in the codebase
- TestNode: a test function

Edge weights:
- direct_call: 1.0 (test directly calls function)
- indirect_call: 0.7 (test calls function that calls target)
- import_dependency: 0.3 (test imports module containing function)
"""

from __future__ import annotations
import ast
import os
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

@dataclass
class FunctionNode:
    name: str
    file: str
    calls: List[str] = field(default_factory=list)
    called_by: List[str] = field(default_factory=list)

@dataclass
class TestNode:
    name: str
    file: str
    tests_functions: List[str] = field(default_factory=list)
    weight: float = 0.0

@dataclass
class Edge:
    test_name: str
    function_name: str
    weight: float
    relationship: str  # direct_call, indirect_call, import_dependency

class CodeTestGraph:

    def __init__(self):
        self.functions: Dict[str, FunctionNode] = {}
        self.tests: Dict[str, TestNode] = {}
        self.edges: List[Edge] = []

    def build_from_directory(self, directory: str) -> None:
        """Parse all Python files and build the graph."""

        # Step 1: Parse all source files
        for filename in os.listdir(directory):
            if not filename.endswith('.py'):
                continue
            filepath = os.path.join(directory, filename)

            with open(filepath, 'r') as f:
                source = f.read()

            try:
                tree = ast.parse(source)
            except SyntaxError:
                continue

            is_test_file = filename.startswith('test_')

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_name = node.name

                    # Extract function calls within this function
                    calls = []
                    for child in ast.walk(node):
                        if isinstance(child, ast.Call):
                            if isinstance(child.func, ast.Name):
                                calls.append(child.func.id)
                            elif isinstance(child.func, ast.Attribute):
                                calls.append(child.func.attr)

                    if is_test_file:
                        # This is a test function
                        self.tests[func_name] = TestNode(
                            name=func_name,
                            file=filename,
                            tests_functions=calls,
                        )
                    else:
                        # This is a source function
                        self.functions[func_name] = FunctionNode(
                            name=func_name,
                            file=filename,
                            calls=calls,
                        )

        # Step 2: Build edges
        self._build_edges()

    def _build_edges(self) -> None:
        """Create weighted edges between tests and functions."""
        for test_name, test_node in self.tests.items():
            for called_func in list(test_node.tests_functions):

                # Direct call: test calls the function directly
                if called_func in self.functions:
                    self.edges.append(Edge(
                        test_name=test_name,
                        function_name=called_func,
                        weight=1.0,
                        relationship="direct_call",
                    ))

                # Indirect call: test calls function A which calls function B
                if called_func in self.functions:
                    for transitive_call in self.functions[called_func].calls:
                        if transitive_call in self.functions:
                            # Avoid duplicate edges
                            existing = any(
                                e.test_name == test_name and
                                e.function_name == transitive_call
                                for e in self.edges
                            )
                            if not existing:
                                self.edges.append(Edge(
                                    test_name=test_name,
                                    function_name=transitive_call,
                                    weight=0.7,
                                    relationship="indirect_call",
                                ))

    def get_impact_scores(self, changed_function: str) -> List[Tuple[str, float]]:
        """
        Compute impact scores for all tests given a function change.

        Impact(test) = sum(edge_weight) for all edges connecting
                       test to changed_function or its dependents

        Returns sorted list of (test_name, impact_score) descending.
        """
        scores = {}

        for edge in self.edges:
            if edge.function_name == changed_function:
                test = edge.test_name
                if test not in scores:
                    scores[test] = 0.0
                scores[test] += edge.weight

        # Also propagate to tests of functions that call changed_function
        callers = [
            fname for fname, fnode in self.functions.items()
            if changed_function in fnode.calls
        ]

        for caller in callers:
            for edge in self.edges:
                if edge.function_name == caller:
                    test = edge.test_name
                    if test not in scores:
                        scores[test] = 0.0
                    scores[test] += edge.weight * 0.5  # attenuate propagated impact

        return sorted(scores.items(), key=lambda x: x[1], reverse=True)

    def get_top_k_tests(self, changed_function: str, k: int = 5) -> List[str]:
        """Get top-K most likely affected tests."""
        scored = self.get_impact_scores(changed_function)
        return [test for test, score in scored[:k]]

    def summary(self) -> dict:
        return {
            "functions": len(self.functions),
            "tests": len(self.tests),
            "edges": len(self.edges),
            "avg_edges_per_test": len(self.edges) / max(len(self.tests), 1),
        }
