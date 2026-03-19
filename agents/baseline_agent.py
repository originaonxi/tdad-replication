"""
Baseline Agent: Claude with no special context.
Just told to fix the bug. No graph, no TDD instructions.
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
    Ask Claude to fix the bug with minimal context.
    Returns the fixed code for the affected file.
    """

    # Read the current (buggy) file
    filepath = os.path.join(codebase_dir, bug["file"])
    with open(filepath, 'r') as f:
        current_code = f.read()

    prompt = f"""Fix this bug in the Python code.

Bug description: {bug["description"]}
File: {bug["file"]}
Function with bug: {bug["function"]}

Current code:
```python
{current_code}
```

Return ONLY the complete fixed Python file. No explanation.
No markdown. Just the raw Python code."""

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    return msg.content[0].text.strip()
