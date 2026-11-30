"""Tests for docs_gate.py '## Tests' section. Run: python dev/fsdevops-qa/tests/test_docs_gate.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import docs_gate  # noqa: E402

FEATURE = """# F

**Status:** beta | **Since:** 0.1.0 | **Updated:** 0.1.0

## Context
why
## Behaviour
what
## How it works
how
## UI
ui
{tests}## Limits & known issues
none
## History
- 0.1.0: first
"""


def run(tests_block):
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        (r / "docs/features").mkdir(parents=True)
        for f in ("README.md", "docs/setup.md", "docs/architecture.md", "docs/ops.md"):
            (r / f).write_text("x\n")
        (r / "CHANGELOG.md").write_text("# Changelog\n\n## [Unreleased]\n")
        (r / "docs/features/README.md").write_text(
            "| Feature | Status | Since | File |\n|---|---|---|---|\n| F | beta | 0.1.0 | [f.md](f.md) |\n")
        (r / "docs/features/f.md").write_text(FEATURE.format(tests=tests_block))
        rows = []
        docs_gate.static_checks(r, lambda res, c, det="": rows.append((c, res, det)))
        return [x for x in rows if x[0].startswith("docs/features/*.md")][0]


class TestsSection(unittest.TestCase):
    def test_passes_with_tests_body(self):
        self.assertEqual(run("## Tests\nRan scenario A on Windows; test_x. 2026-11-30, 0.1.0\n")[1], "PASS")

    def test_fails_when_tests_missing(self):
        r = run("")
        self.assertEqual(r[1], "FAIL")
        self.assertIn("missing '## Tests'", r[2])

    def test_fails_when_tests_empty(self):
        r = run("## Tests\n\n")
        self.assertEqual(r[1], "FAIL")
        self.assertIn("'## Tests' is empty", r[2])


if __name__ == "__main__":
    unittest.main()
