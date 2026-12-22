#!/usr/bin/env python3
"""Mechanical QA gate for Flutter/Dart and React projects. Standard library only.

Usage: python qa_gate.py <dir> [--target windows|apk|appbundle|web|ios|none] [--fix]
Prints a PASS / FAIL / NOT RUN table. Exit code 1 if any step FAILs.
The "docs" step runs docs_gate.py (documentation standard); it needs a git checkout with a base branch for its diff checks.
React projects (package.json, no Flutter) run the project's own scripts: format:check, lint, typecheck, test,
build, size, e2e, a11y. A missing script or tool is NOT RUN. --target only matters as "none" (no build).
"""
import argparse
import platform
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


def web_gate(root, target, fix):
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
    for step, script in WEB_STEPS:
        if script not in scripts:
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
    results.append(docs_step(root))
    return report(results, ver)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--target", default="windows" if WIN else "none")
    ap.add_argument("--fix", action="store_true")
    a = ap.parse_args()
    root = Path(a.dir).resolve()
    if (root / "package.json").exists() and detect_project.detect(root)["stack"] == "react":
        return web_gate(root, a.target, a.fix)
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
