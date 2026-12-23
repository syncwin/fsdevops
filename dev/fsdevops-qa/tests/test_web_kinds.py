"""Tests for plain JavaScript and extension detection and gate; no tool is run.
Run: python dev/fsdevops-qa/tests/test_web_kinds.py"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import qa_gate  # noqa: E402  (adds the detect_project folder to the path)
import detect_project  # noqa: E402

PAGE = {"index.html": "<script src='app.js'></script>", "app.js": "1"}
MV3 = {"manifest_version": 3, "name": "a", "version": "1.0", "background": {"service_worker": "bg.js"},
       "permissions": ["storage"]}


@contextlib.contextmanager
def project(files):
    with tempfile.TemporaryDirectory() as d:
        for name, text in files.items():
            p = Path(d, name)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text if isinstance(text, str) else json.dumps(text))
        yield Path(d).resolve()


def stack(files):
    with project(files) as d:
        return detect_project.detect(d)["stack"]


def gate(files, codes=None):
    """(exit code, {step: result}, commands run) with fake tools."""
    calls = []

    def fake(cmd, cwd):
        if cmd[0] == sys.executable:
            return 0, []
        calls.append(cmd)
        return (codes or {}).get(cmd[1], (0, ["ok"]))

    with project(files) as d:
        out = io.StringIO()
        with mock.patch.object(qa_gate, "run", fake), contextlib.redirect_stdout(out), \
                mock.patch.object(qa_gate.shutil, "which", lambda n: n), \
                mock.patch.object(sys, "argv", ["qa_gate.py", str(d)]):
            code = qa_gate.main()
    rows = {l[:16].strip(): l[17:25].strip() for l in out.getvalue().splitlines()[2:]}
    return code, rows, calls


class Detect(unittest.TestCase):
    def test_plain_javascript(self):
        self.assertEqual(stack(PAGE), "javascript")
        self.assertEqual(stack({**PAGE, "package.json": {}}), "javascript")

    def test_not_plain(self):
        for dep in ("express", "vue"):
            files = {**PAGE, "package.json": {"dependencies": {dep: "1"}}}
            self.assertEqual(stack(files), "node (not supported yet)")
        self.assertEqual(stack({"package.json": {}, "server.js": "1"}), "node (not supported yet)")

    def test_extension(self):
        self.assertEqual(stack({"manifest.json": MV3, "bg.js": "1"}), "extension")
        self.assertEqual(stack({"manifest.json": MV3, "package.json": {"dependencies": {"react": "1"}}}),
                         "extension")
        self.assertIn("not supported", stack({"manifest.json": {**MV3, "manifest_version": 2}}))
        self.assertEqual(stack({**PAGE, "manifest.json": {"name": "pwa"}}), "javascript")


class Gate(unittest.TestCase):
    def test_javascript_without_scripts(self):
        code, rows, calls = gate({**PAGE, "app.test.js": "1"})
        self.assertEqual((code, rows["syntax"], rows["unit"], rows["lint"]), (0, "PASS", "PASS", "NOT RUN"))
        self.assertIn(["node", "--test"], calls)
        self.assertNotIn("bundle size", rows)
        self.assertEqual(gate(PAGE)[1]["unit"], "NOT RUN")

    def test_syntax_error_and_module_ambiguity(self):
        code, rows, _ = gate(PAGE, {"--check": (1, ["SyntaxError: bad"])})
        self.assertEqual((code, rows["syntax"]), (1, "FAIL"))
        code, rows, _ = gate(PAGE, {"--check": (1, ["Cannot use import statement outside a module"])})
        self.assertEqual((code, rows["syntax"]), (0, "NOT RUN"))

    def test_extension_checks(self):
        code, rows, _ = gate({"manifest.json": MV3, "bg.js": "1"})
        self.assertEqual((code, rows["manifest"], rows["package"]), (0, "PASS", "PASS"))
        for files in ({"manifest.json": MV3}, {"manifest.json": MV3, "bg.js": "1", ".env": "A=1"},
                      {"manifest.json": MV3, "bg.js": "1", "p.html": '<script src="https://x.test/a.js"></script>'}):
            code, rows, _ = gate(files)
            self.assertEqual((code, rows["package"]), (1, "FAIL"))

    def test_extension_needs_built_dist(self):
        rows = gate({"manifest.json": MV3, "package.json": {"scripts": {"build": "x"}}})[1]
        self.assertEqual(rows["package"], "NOT RUN")


if __name__ == "__main__":
    unittest.main()
