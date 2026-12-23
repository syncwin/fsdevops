#!/usr/bin/env python3
"""Detect the stack and shape of an app project. Standard library only.

Usage: python detect_project.py <dir> [--json]
"""
import json
import os
import re
import sys
from pathlib import Path

SKIP = {".git", ".dart_tool", "build", "node_modules", ".fvm", "Pods"}
LIBS = {
    "state": ["flutter_riverpod", "riverpod", "hooks_riverpod", "flutter_bloc", "provider", "get", "signals", "mobx"],
    "routing": ["go_router", "auto_route", "beamer"],
    "models": ["freezed", "json_serializable", "built_value"],
    "database": ["drift", "sqflite", "isar", "hive", "objectbox", "shared_preferences"],
    "http": ["dio", "http", "chopper", "retrofit"],
    "codegen": ["build_runner", "riverpod_generator"],
    "lints": ["flutter_lints", "very_good_analysis", "lints"],
}
TARGETS = ["windows", "android", "ios", "web", "macos", "linux"]
WEB_SKIP = SKIP | {"dist"}
WEB_LIBS = {
    "routing": ["react-router", "react-router-dom", "@tanstack/react-router", "wouter"],
    "state": ["zustand", "redux", "@reduxjs/toolkit", "jotai", "mobx", "recoil"],
    "data": ["@tanstack/react-query", "swr", "@apollo/client"],
    "tests": ["vitest", "jest", "@testing-library/react", "@playwright/test", "playwright", "cypress",
              "axe-core", "@axe-core/playwright"],
}
LOCKFILES = {"bun.lock": "bun", "bun.lockb": "bun", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn",
             "package-lock.json": "npm", "npm-shrinkwrap.json": "npm"}
# A dependency on any of these means the project is not a plain JavaScript web app.
NOT_PLAIN = {"react", "vue", "svelte", "@angular/core", "preact", "solid-js", "astro", "nuxt", "next",
             "react-native", "expo", "express", "fastify", "koa", "@nestjs/core", "@hapi/hapi"}
OTHER_BUNDLERS = {"webpack", "parcel", "rollup", "esbuild", "@rspack/core", "@rsbuild/core", "react-scripts"}


def pubspecs(root):
    for p in root.rglob("pubspec.yaml"):
        if not SKIP.intersection(p.relative_to(root).parts):
            yield p


def deps(text):
    return set(re.findall(r"^\s{2}([a-z_][a-z0-9_]*):", text, re.M))


def package_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def package_deps(data):
    found = set()
    for key in ("dependencies", "devDependencies", "peerDependencies"):
        if isinstance(data.get(key), dict):
            found |= set(data[key])
    return found


def package_manager(root):
    for name, pm in LOCKFILES.items():
        if (root / name).is_file():
            return pm
    pm = str(package_json(root / "package.json").get("packageManager", "")).split("@")[0]
    return pm if pm in ("bun", "pnpm", "yarn", "npm") else None


def web_files(root):
    """Files outside dependency and build folders (not even walked: node_modules is large)."""
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(set(dirs) - WEB_SKIP)
        yield from (Path(folder, n) for n in names)


def plain_facts(root, found, packs):
    """Facts shared by extension and plain JavaScript projects."""
    deps_ = set().union(*[package_deps(d) for _, d in packs])
    return {"package_manager": package_manager(root), "react": "react" in deps_,
            "typescript": "typescript" in deps_ or any(p.name == "tsconfig.json" for p in found),
            "tests": sum(1 for p in found if re.search(r"\.(test|spec)\.[cm]?[jt]sx?$", p.name))}


def detect_web(root):
    """(stack, extra facts) for extension, React, plain JavaScript or other web projects, else (None, {})."""
    found = list(web_files(root))
    packs = [(p, package_json(p)) for p in sorted(found) if p.name == "package.json"]
    manifests = sorted((p for p in found if p.name == "manifest.json" and "manifest_version" in package_json(p)),
                       key=lambda p: (len(p.parts), str(p)))
    if manifests:
        version = package_json(manifests[0])["manifest_version"]
        facts = plain_facts(root, found, packs)
        facts.update(manifest=manifests[0].relative_to(root).as_posix(), manifest_version=version)
        return ("extension" if version == 3 else "extension (Manifest V2: not supported)"), facts
    if (any(p.name == "index.html" for p in found) and any(p.suffix == ".js" for p in found)
            and not any(package_deps(d) & NOT_PLAIN for _, d in packs)):
        return "javascript", plain_facts(root, found, packs)
    if not packs:
        return None, {}
    every = [package_deps(d) for _, d in packs]
    web = [d for d in every if "react" in d and not d & {"next", "react-native", "expo"}]
    all_deps = set().union(*every)
    unsupported = [n for n, keys in (("next (plan only)", {"next"}), ("react-native", {"react-native", "expo"}))
                   if all_deps & keys]
    if not web:
        if "next" in all_deps:
            return "next (not supported: plan only)", {}
        if all_deps & {"react-native", "expo"}:
            return "react-native (not supported)", {}
        return "node (not supported yet)", {}
    pm = package_manager(root)
    scripts = [str(v) for _, d in packs if isinstance(d.get("scripts"), dict) for v in d["scripts"].values()]
    if "vite" in all_deps:
        bundler = "vite"
    elif all_deps & OTHER_BUNDLERS:
        bundler = "other"
    else:
        bundler = "bun" if pm == "bun" or any(re.search(r"\bbun\b", s) for s in scripts) else "other"
    styling = [n for n, dep in (("tailwind", "tailwindcss"), ("mui", "@mui/material")) if dep in all_deps]
    if not styling or any(p.suffix == ".css" for p in found):
        styling.append("css")
    libs = {k: sorted(all_deps.intersection(v)) for k, v in WEB_LIBS.items()}
    if any(re.search(r"\bbun test\b", s) for s in scripts):
        libs["tests"].append("bun test")
    typescript = "typescript" in all_deps or any((p.parent / "tsconfig.json").is_file() for p, _ in packs)
    tests = sum(1 for p in found if re.search(r"\.(test|spec)\.[jt]sx?$", p.name))
    facts = {"package_manager": pm, "bundler": bundler, "styling": styling, "typescript": typescript,
             "libraries": libs, "tests": tests,
             "packages": [{"path": p.parent.relative_to(root).as_posix(), "name": d.get("name")} for p, d in packs]}
    if unsupported:
        facts["unsupported"] = unsupported
    return "react", facts


def detect(root):
    out = {"root": str(root), "stack": None, "packages": [], "libraries": {}, "targets": {},
           "workspace": False, "builder": None, "ownership_file": False, "tests": 0}
    files = list(pubspecs(root))
    if files:
        all_deps = set()
        for p in files:
            text = p.read_text(encoding="utf-8", errors="ignore")
            name = re.search(r"^name:\s*(\S+)", text, re.M)
            flutter = bool(re.search(r"^\s+flutter:\s*\n\s+sdk:\s*flutter", text, re.M))
            sdk = re.search(r"^\s+sdk:\s*['\"]?([^'\"\n]+)", text, re.M)
            if p.parent == root and re.search(r"^workspace:", text, re.M):
                out["workspace"] = True
            out["packages"].append({"path": str(p.parent.relative_to(root)) or ".",
                                    "name": name.group(1) if name else None,
                                    "flutter": flutter, "dart_sdk": sdk.group(1).strip() if sdk else None})
            all_deps |= deps(text)
            for t in TARGETS:
                if (p.parent / t).is_dir():
                    out["targets"].setdefault(t, []).append(str(p.parent.relative_to(root)) or ".")
        out["stack"] = "flutter" if any(x["flutter"] for x in out["packages"]) else "dart"
        out["libraries"] = {k: sorted(all_deps.intersection(v)) for k, v in LIBS.items()}
    web_stack, facts = detect_web(root)
    # Flutter wins; a Dart package stays Dart unless the folder is a React app.
    if web_stack and out["stack"] != "flutter" and (web_stack in ("react", "extension") or not files):
        out["stack"] = web_stack
        out.update(facts)
    elif files:
        pass
    elif any(root.iterdir()):
        out["stack"] = "unknown"
    else:
        out["stack"] = "empty"
    if any(root.rglob(".nowa")):
        out["builder"] = "nowa (visual builder: follow ownership rules)"
    out["ownership_file"] = (root / ".claude" / "ownership.md").exists()
    if out["stack"] in ("flutter", "dart", "unknown", "empty"):
        out["tests"] = sum(1 for p in root.rglob("*_test.dart") if not SKIP.intersection(p.parts))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = Path(args[0] if args else ".").resolve()
    if not root.is_dir():
        print(f"Not a folder: {root}")
        return 2
    out = detect(root)
    if "--json" in sys.argv:
        print(json.dumps(out, indent=2))
    else:
        for k, v in out.items():
            print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
