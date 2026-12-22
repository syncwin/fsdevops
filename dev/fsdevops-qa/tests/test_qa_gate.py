"""Tests for qa_gate.py web gate; no tool is run. Run: python dev/fsdevops-qa/tests/test_qa_gate.py"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import qa_gate  # noqa: E402

ALL = ["format:check", "lint", "typecheck", "test", "build", "size", "e2e", "a11y"]


def gate(scripts, codes=None, which=True, args=()):
    """Run main() on a React folder with fake tools: (exit code, {step: result}, commands run)."""
    calls = []

    def fake(cmd, cwd):
        if cmd[0] == sys.executable:  # docs step
            return 0, []
        calls.append(cmd[1:])
        return (codes or {}).get(cmd[-1], (0, ["ok"]))

    with tempfile.TemporaryDirectory() as d:
        Path(d, "package.json").write_text(json.dumps(
            {"dependencies": {"react": "1"}, "scripts": dict.fromkeys(scripts, "x")}))
        out = io.StringIO()
        with mock.patch.object(qa_gate, "run", fake), contextlib.redirect_stdout(out), \
                mock.patch.object(qa_gate.shutil, "which", lambda n: n if which else None), \
                mock.patch.object(sys, "argv", ["qa_gate.py", d, *args]):
            code = qa_gate.main()
    rows = {l[:16].strip(): l[17:25].strip() for l in out.getvalue().splitlines()[2:]}
    return code, rows, [c[-1] for c in calls if c[0] == "run"]


class WebGate(unittest.TestCase):
    def test_all_pass_in_order(self):
        code, rows, ran = gate(ALL)
        self.assertEqual((code, ran), (0, ALL))
        self.assertEqual(list(rows), ["format", "lint", "types", "unit", "build", "bundle size", "e2e", "axe", "docs"])

    def test_missing_script_is_not_run(self):
        code, rows, ran = gate(["lint"])
        self.assertEqual((code, ran, rows["lint"], rows["unit"], rows["axe"]),
                         (0, ["lint"], "PASS", "NOT RUN", "NOT RUN"))

    def test_fail_and_missing_tool(self):
        code, rows, _ = gate(ALL, {"lint": (127, ["not found"]), "build": (1, ["boom"])})
        self.assertEqual((code, rows["lint"], rows["build"], rows["bundle size"]), (1, "NOT RUN", "FAIL", "NOT RUN"))

    def test_no_package_manager_and_target_none(self):
        _, rows, ran = gate(ALL, which=False)
        self.assertEqual((ran, rows["format"]), ([], "NOT RUN"))
        _, rows, ran = gate(ALL, args=["--target", "none"])
        self.assertEqual((rows["build"], rows["bundle size"]), ("NOT RUN", "NOT RUN"))


if __name__ == "__main__":
    unittest.main()
