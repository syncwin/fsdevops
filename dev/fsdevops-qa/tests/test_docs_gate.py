"""Tests for docs_gate.py '## Tests' section and code diff checks. Run: python dev/fsdevops-qa/tests/test_docs_gate.py"""
import subprocess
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


def diff(*paths):
    """Commit a base with a changelog, add the files, return {check: result} of the diff checks."""
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        (r / "CHANGELOG.md").write_text("# Changelog\n\n## [Unreleased]\n")
        for cmd in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@example.invalid",
                    "-c", "commit.gpgsign=false", "commit", "-qm", "base"]):
            subprocess.run(["git", *cmd], cwd=r, check=True, capture_output=True)
        for p in paths:
            (r / p).parent.mkdir(parents=True, exist_ok=True)
            (r / p).write_text("x\n")
        rows = []
        docs_gate.diff_checks(r, lambda res, c, det="": rows.append((c.split(" vs ")[0], res)), "HEAD")
        return dict(rows)


class DiffChecks(unittest.TestCase):
    def test_tsx_without_changelog_line_fails(self):
        r = diff("src/features/notes/List.tsx")
        self.assertEqual(r["CHANGELOG [Unreleased] updated"], "FAIL")
        self.assertEqual(r["feature docs for touched features"], "FAIL")

    def test_tsx_test_alone_is_not_code(self):
        self.assertEqual(diff("src/features/notes/List.test.tsx"), {"code changed": "PASS"})

    def test_dart_still_counts(self):
        self.assertEqual(diff("lib/notes/list.dart")["CHANGELOG [Unreleased] updated"], "FAIL")

    def test_is_code(self):
        for p in ("src/a.ts", "apps/web/src/a.jsx", "src/styles/a.css", "lib/a.dart"):
            self.assertTrue(docs_gate.is_code(p), p)
        for p in ("a.ts", "src/a.spec.ts", "src/__tests__/a.ts", "src/e2e/a.ts", "src/a.d.ts", "src/a.gen.ts",
                  "src/generated/a.ts", "node_modules/x/src/a.js", "dist/src/a.js", "test/a_test.dart",
                  "lib/a.g.dart"):
            self.assertFalse(docs_gate.is_code(p), p)

    def test_feature_slug(self):
        self.assertEqual(docs_gate.feature_slug("src/features/user_notes/x.tsx"), "user-notes")
        for f in ("components", "hooks", "lib", "styles", "tokens", "api", "routes", "pages"):
            self.assertIsNone(docs_gate.feature_slug(f"src/{f}/auth/x.ts"), f)
        self.assertEqual(docs_gate.feature_slug("lib/src/notes/x.dart"), "notes")
        self.assertEqual(docs_gate.feature_slug("lib/pages/x.dart"), "pages")  # Dart unchanged


if __name__ == "__main__":
    unittest.main()
