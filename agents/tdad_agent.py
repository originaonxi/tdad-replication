"""
TDAD Agent: Claude with graph-computed impact context.
Paper finding: This cuts regressions by 70% to 1.82%.

Key difference from TDD: instead of procedural instructions,
we give Claude EXACTLY which tests are most affected, ranked
by the graph-computed impact scores.
"""

from __future__ import annotations
import anthropic
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import ANTHROPIC_API_KEY
from core.ast_graph import CodeTestGraph

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

def fix_bug(bug: dict, codebase_dir: str, graph: CodeTestGraph) -> str:
    """
    Ask Claude to fix the bug with graph-computed impact context.
    Shows exactly which tests are most likely to be affected.
    """

    filepath = os.path.join(codebase_dir, bug["file"])
    with open(filepath, 'r') as f:
        current_code = f.read()

    # Get impact scores from graph
    changed_function = bug["function"]
    impact_scores = graph.get_impact_scores(changed_function)
    top_tests = graph.get_top_k_tests(changed_function, k=5)

    # Read the specific high-impact tests
    high_impact_test_code = ""
    test_files_seen = set()
    for test_name in top_tests:
        for fname in os.listdir(codebase_dir):
            if fname.startswith('test_') and fname not in test_files_seen:
                filepath_test = os.path.join(codebase_dir, fname)
                with open(filepath_test, 'r') as f:
                    content = f.read()
                if test_name in content:
                    high_impact_test_code += f"\n# {fname} (HIGH IMPACT)\n" + content
                    test_files_seen.add(fname)

    # Format impact scores for Claude
    impact_context = "\n".join([
        f"  {test}: impact_score={score:.2f}"
        for test, score in impact_scores[:8]
    ])

    prompt = f"""Fix this bug in the Python code.

Bug: {bug["description"]}
File: {bug["file"]}
Function to fix: {changed_function}

GRAPH IMPACT ANALYSIS -- tests most likely affected by changing {changed_function}:
(Higher score = more likely to be affected by your change)

{impact_context}

CRITICAL: Verify your fix passes these HIGH-IMPACT tests:
{chr(10).join(f"  - {t}" for t in top_tests)}

High-impact test code:
```python
{high_impact_test_code[:3000]}
```

Current code:
```python
{current_code}
```

Fix ONLY the {changed_function} function. Verify the listed tests mentally.
Return ONLY the complete fixed Python file. No explanation. Just raw Python."""

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    return msg.content[0].text.strip()
