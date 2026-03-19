"""
TDD Agent: Claude with Test-Driven Development instructions.
Paper finding: TDD prompting INCREASES regressions to 9.94%.
This agent replicates that condition.
"""

from __future__ import annotations
import anthropic
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import ANTHROPIC_API_KEY

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

def fix_bug(bug: dict, codebase_dir: str) -> str:
    """
    Ask Claude to fix the bug using TDD methodology.
    Gives procedural instructions: write tests first, then fix.
    """

    filepath = os.path.join(codebase_dir, bug["file"])
    with open(filepath, 'r') as f:
        current_code = f.read()

    # Read all test files for context
    test_files = ""
    for fname in os.listdir(codebase_dir):
        if fname.startswith('test_'):
            with open(os.path.join(codebase_dir, fname), 'r') as f:
                test_files += f"\n# {fname}\n" + f.read()

    prompt = f"""You are an expert programmer using Test-Driven Development (TDD).

Bug to fix: {bug["description"]}
File: {bug["file"]}
Function: {bug["function"]}

IMPORTANT: Follow TDD principles:
1. First, understand what tests should pass
2. Consider the full test suite impact
3. Make tests pass without breaking other tests
4. Run tests mentally before finalizing

Existing tests:
```python
{test_files}
```

Current buggy code:
```python
{current_code}
```

Using TDD methodology, fix the bug. Consider all tests carefully.
Return ONLY the complete fixed Python file. No explanation.
No markdown. Just the raw Python code."""

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    return msg.content[0].text.strip()
