#!/usr/bin/env python3
"""Mechanical QA gate for Flutter/Dart, web and Chrome extension projects. Standard library only.

Usage: python qa_gate.py <dir> [--target windows|apk|appbundle|web|ios|none] [--fix]
Prints a PASS / FAIL / NOT RUN table. Exit code 1 if any step FAILs.
The "docs" step runs docs_gate.py (documentation standard); it needs a git checkout with a base branch for its diff checks.
React projects (package.json, no Flutter) run the project's own scripts: format:check, lint, typecheck, test,
build, size, e2e, a11y. A missing script or tool is NOT RUN. --target only matters as "none" (no build).
Plain JavaScript also gets node --check (and node --test without a test script); extensions get manifest and
package contents checks.
"""
import argparse
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "fsdevops-plan" / "scripts"))
import detect_project  # noqa: E402

WIN = sys.platform == "win32"
WEB_STEPS = [("format", "format:check"), ("lint", "lint"), ("types", "typecheck"), ("unit", "test"),
             ("build", "build"), ("bundle size", "size"), ("e2e", "e2e"), ("axe", "a11y")]


def run(cmd, cwd):
    try:
        # No shell: resolve the executable (flutter.bat on Windows) and pass a fixed argument list.
        exe = shutil.which(cmd[0])
        if not exe:
            return 127, [f"{cmd[0]} not found on PATH"]
        p = subprocess.run([exe, *cmd[1:]], cwd=cwd, capture_output=True, text=True, errors="replace",
                           timeout=1800)
        out = (p.stdout + p.stderr).strip().splitlines()
        return p.returncode, out[-15:]
    except subprocess.TimeoutExpired:
        return 124, ["timed out after 30 min"]


def docs_step(root):
    """Documentation standard (docs_gate.py, same folder): changelog, feature docs, index."""
    code, out = run([sys.executable, str(Path(__file__).with_name("docs_gate.py")), str(root)], root)
    bad = [l.strip() for l in out if " FAIL " in l]
    notrun = [l.strip() for l in out if " NOT RUN " in l]
    if code == 0 and notrun:
        return ("docs", "NOT RUN", " | ".join(notrun[:1]) + " (static checks passed)")
    return ("docs", "PASS" if code == 0 else "FAIL", " | ".join(bad[:3]) if code else "")


def missing_tool(code, out):
    return code in (127, 9009) or (code != 0 and any("is not recognized as an internal or external command" in l
                                                     for l in out))


NODE_TEST = re.compile(r"(^|/)(test/.*|test|test-[^/]*|[^/]*[._-]test)\.[cm]?js$")
MODULE_ERRORS = ("Cannot use import statement outside a module", "Unexpected token 'export'")


def js_files(root):
    return [p for p in detect_project.web_files(root) if p.suffix in (".js", ".mjs", ".cjs")
            and not p.name.endswith(".min.js")]


def syntax_step(root):
    files = js_files(root)
    if not files or not shutil.which("node"):
        return ("syntax", "NOT RUN", "node not on PATH" if files else "no .js files")
    skipped = []
    for p in files:
        code, out = run(["node", "--check", str(p)], root)
        if code:
            if not any(e in line for line in out for e in MODULE_ERRORS):
                return ("syntax", "FAIL", f"{p.name}: " + " | ".join(out[-5:]))
            skipped.append(p.name)
    if skipped:
        return ("syntax", "NOT RUN", "read as CommonJS: " + ", ".join(skipped[:3]))
    return ("syntax", "PASS", "")


def node_test_step(root):
    if not any(NODE_TEST.search(p.relative_to(root).as_posix()) for p in js_files(root)):
        return ("unit", "NOT RUN", "no test script and no test files")
    if not shutil.which("node"):
        return ("unit", "NOT RUN", "node not on PATH")
    code, out = run(["node", "--test"], root)
    return ("unit", "PASS" if code == 0 else "FAIL", "" if code == 0 else " | ".join(out[-5:]))


def manifest_files(m):
    """Package paths the manifest names."""
    named = [m.get("background", {}).get("service_worker"), m.get("action", {}).get("default_popup"),
             m.get("options_page"), m.get("options_ui", {}).get("page"), m.get("side_panel", {}).get("default_path")]
    for script in m.get("content_scripts", []):
        named += script.get("js", []) + script.get("css", [])
    return [n.split("?")[0].split("#")[0].lstrip("/") for n in named if n]


def extension_steps(root, manifest_path, has_build):
    source = root / manifest_path
    built = (root / "dist" / "manifest.json").is_file()
    folder = root / "dist" if built else source.parent
    m = detect_project.package_json(folder / "manifest.json")
    bad = [k for k in ("name", "version") if not m.get(k)]
    if m.get("manifest_version") != 3:
        bad.append("manifest_version 3")
    perms = m.get("permissions", []) + m.get("host_permissions", [])
    steps = [("manifest", "FAIL", "missing or invalid: " + ", ".join(bad)) if bad else
             ("manifest", "PASS", "permissions: " + (", ".join(map(str, perms)) or "none"))]
    if has_build and not built:
        return steps + [("package", "NOT RUN", "needs a built dist/")]
    problems = [f"missing {n}" for n in manifest_files(m) if not (folder / n).is_file()]
    for p in folder.rglob("*"):
        parts = p.relative_to(folder).parts
        if built and (p.name in ("node_modules", ".git")):
            problems.append(f"{p.name} inside dist")
        if {"node_modules", ".git"}.intersection(parts):
            continue
        if p.is_file() and (p.name.startswith(".env") and p.name != ".env.example" or p.suffix in (".pem", ".key")):
            problems.append(f"secret file {p.name}")
        if p.suffix == ".html" and p.is_file() and re.search(
                r"<script[^>]+src=[\"']?(https?:)?//", p.read_text(encoding="utf-8", errors="ignore"), re.I):
            problems.append(f"remote script in {p.name}")
    steps.append(("package", "FAIL" if problems else "PASS", " | ".join(problems[:3])))
    return steps


def web_gate(root, target, fix, facts):
    scripts = detect_project.package_json(root / "package.json").get("scripts")
    scripts = scripts if isinstance(scripts, dict) else {}
    pm = detect_project.package_manager(root) or "npm"
    have = shutil.which(pm)
    results, ver = [], None
    if have:
        _, out = run([pm, "--version"], root)
        ver = f"{pm} {out[0]}" if out else pm
    if fix:
        results.append(("fix", "NOT RUN", "--fix is Flutter only; run the project's own fix scripts"))
    built = False
    stack = facts["stack"]
    plain = stack == "javascript" or (stack == "extension" and not facts["react"] and not facts["typescript"])
    if plain:
        results.append(syntax_step(root))
    for step, script in WEB_STEPS:
        if plain and step == "unit" and script not in scripts:
            results.append(node_test_step(root))
        elif plain and step == "bundle size" and script not in scripts:
            continue
        elif script not in scripts:
            results.append((step, "NOT RUN", f"no '{script}' script in package.json"))
        elif not have:
            results.append((step, "NOT RUN", f"{pm} not on PATH"))
        elif step == "build" and target == "none":
            results.append((step, "NOT RUN", "--target none"))
        elif step == "bundle size" and not built:
            results.append((step, "NOT RUN", "needs a passing build"))
        else:
            code, out = run([pm, "run", script], root)
            res = "NOT RUN" if missing_tool(code, out) else "PASS" if code == 0 else "FAIL"
            built = built or (step == "build" and res == "PASS")
            results.append((step, res, "" if res == "PASS" else " | ".join(out[-5:])))
    if stack == "extension":
        results += extension_steps(root, facts["manifest"], "build" in scripts)
    results.append(docs_step(root))
    return report(results, ver)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--target", default="windows" if WIN else "none")
    ap.add_argument("--fix", action="store_true")
    a = ap.parse_args()
    root = Path(a.dir).resolve()
    facts = detect_project.detect(root) if root.is_dir() else {}
    if facts.get("stack") in ("react", "javascript", "extension"):
        return web_gate(root, a.target, a.fix, facts)
    if not (root / "pubspec.yaml").exists():
        sys.exit(f"No pubspec.yaml in {root}")
    results = []
    if not shutil.which("flutter"):
        for step in ["pub get", "format", "fix", "analyze", "test", "codegen", f"build {a.target}"]:
            results.append((step, "NOT RUN", "Flutter SDK not on PATH"))
        results.append(docs_step(root))
        return report(results, None)
    _, ver = run(["flutter", "--version"], root)
    flutter_ver = ver[0] if ver else "unknown"
    pub = (root / "pubspec.yaml").read_text(encoding="utf-8", errors="ignore")

    if a.fix:
        run(["dart", "format", "."], root)
        run(["dart", "fix", "--apply"], root)

    steps = [
        ("pub get", ["flutter", "pub", "get"]),
        ("format", ["dart", "format", "--output=none", "--set-exit-if-changed", "."]),
        ("fix (dry run)", ["dart", "fix", "--dry-run"]),
        ("analyze", ["flutter", "analyze", "--fatal-infos"]),
    ]
    for name, cmd in steps:
        code, out = run(cmd, root)
        ok = code == 0
        if name == "fix (dry run)":
            ok = code == 0 and not any("proposed fixes" in l.lower() and not l.strip().startswith("0") for l in out)
        results.append((name, "PASS" if ok else "FAIL", "" if ok else " | ".join(out[-5:])))

    has_tests = any(p for p in root.rglob("*_test.dart") if ".dart_tool" not in p.parts)
    if has_tests:
        code, out = run(["flutter", "test"], root)
        results.append(("test", "PASS" if code == 0 else "FAIL", out[-1] if out else ""))
    else:
        results.append(("test", "FAIL", "no *_test.dart files"))

    if "build_runner" in pub or any("build_runner" in p.read_text(encoding="utf-8", errors="ignore")
                                    for p in root.rglob("pubspec.yaml") if ".dart_tool" not in p.parts):
        code, out = run(["dart", "run", "build_runner", "build", "--delete-conflicting-outputs"], root)
        results.append(("codegen", "PASS" if code == 0 else "FAIL", "" if code == 0 else out[-1]))
    else:
        results.append(("codegen", "PASS", "not used"))

    results.append(docs_step(root))

    t = a.target
    if t == "none":
        results.append(("build", "NOT RUN", "--target none"))
    elif t == "ios" and platform.system() != "Darwin":
        results.append(("build ios", "NOT RUN", "needs macOS or a cloud macOS build"))
    elif t == "windows" and not WIN:
        results.append(("build windows", "NOT RUN", "needs Windows"))
    else:
        app = next((p.parent for p in sorted(root.rglob("pubspec.yaml"))
                    if (p.parent / "lib" / "main.dart").exists() and ".dart_tool" not in p.parts), root)
        args = ["flutter", "build", t, "--release"] + (["--wasm"] if t == "web" else [])
        code, out = run(args, app)
        results.append((f"build {t}", "PASS" if code == 0 else "FAIL", "" if code == 0 else " | ".join(out[-5:])))
    return report(results, flutter_ver)


def report(results, ver):
    print(f"Toolchain: {ver or 'not found'}")
    print(f"{'Step':<16} {'Result':<8} Detail")
    for s, r, d in results:
        print(f"{s:<16} {r:<8} {d}")
    return 1 if any(r == "FAIL" for _, r, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main())
