"""
Run the README example marked as runnable, so the headline usage stays in step with the API.
"""

from pathlib import Path
import re

import pandas as pd

README = Path(__file__).resolve().parents[2] / "README.md"
MARKER = "<!-- readme-example: runnable -->"


def _runnable_examples() -> list[str]:
    text = README.read_text(encoding="utf-8")
    pattern = re.escape(MARKER) + r"\s*```python\n(.*?)```"
    return re.findall(pattern, text, flags=re.DOTALL)


def test_readme_has_a_runnable_example():
    assert _runnable_examples(), f"No code block marked with {MARKER} in README.md"


def test_readme_runnable_example_executes():
    for code in _runnable_examples():
        namespace: dict = {}
        exec(compile(code, str(README), "exec"), namespace)  # noqa: S102

        joined = namespace["joined"]
        assert list(joined["name"]) == ["Practice A", "Practice B"]
        assert namespace["period_start"] == pd.Timestamp("2024-07-01")
