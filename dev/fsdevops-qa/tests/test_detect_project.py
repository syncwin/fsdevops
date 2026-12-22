"""Tests for detect_project.py React detection. Run: python dev/fsdevops-qa/tests/test_detect_project.py"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "fsdevops-plan" / "scripts"))
import detect_project  # noqa: E402

FLUTTER = "name: a\ndependencies:\n  flutter:\n    sdk: flutter\n"


def detect(files):
    with tempfile.TemporaryDirectory() as d:
        for name, text in files.items():
            p = Path(d, name)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text if isinstance(text, str) else json.dumps(text))
        return detect_project.detect(Path(d).resolve())


class React(unittest.TestCase):
    def test_react_facts(self):
        deps = ["react", "react-router", "tailwindcss", "zustand", "@tanstack/react-query", "vitest"]
        r = detect({"package.json": {"dependencies": dict.fromkeys(deps, "1")}, "bun.lock": "",
                    "tsconfig.json": "{}"})
        self.assertEqual((r["stack"], r["package_manager"], r["bundler"], r["styling"], r["typescript"]),
                         ("react", "bun", "bun", ["tailwind"], True))
        self.assertEqual(r["libraries"], {"routing": ["react-router"], "state": ["zustand"],
                                          "data": ["@tanstack/react-query"], "tests": ["vitest"]})

    def test_vite_mui_npm(self):
        r = detect({"package.json": {"dependencies": {"react": "1", "@mui/material": "1", "vite": "1"}},
                    "package-lock.json": "{}"})
        self.assertEqual((r["package_manager"], r["bundler"], r["styling"], r["typescript"]),
                         ("npm", "vite", ["mui"], False))

    def test_not_supported(self):
        for dep, word in (("next", "next"), ("expo", "react-native"), ("react-native", "react-native")):
            r = detect({"package.json": {"dependencies": {"react": "1", dep: "1"}}})
            self.assertTrue(r["stack"].startswith(word) and "not supported" in r["stack"], r["stack"])
        self.assertEqual(detect({"package.json": {}})["stack"], "node (not supported yet)")

    def test_flutter_wins(self):
        r = detect({"pubspec.yaml": FLUTTER, "package.json": {"dependencies": {"react": "1"}}})
        self.assertEqual(r["stack"], "flutter")
        self.assertEqual(detect({"pubspec.yaml": "name: a\n"})["stack"], "dart")
        self.assertEqual(detect({"pubspec.yaml": "name: a\n", "package.json": {}})["stack"], "dart")


if __name__ == "__main__":
    unittest.main()
