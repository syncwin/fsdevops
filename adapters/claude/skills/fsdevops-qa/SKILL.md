---
name: fsdevops-qa
description: Use when the user asks directly to audit any Flutter, web or Chrome extension project. Verification stage of Full-Stack DevOps. Runs the mechanical gate for Flutter and Dart projects (dart format, dart fix dry run, flutter analyze, flutter test, codegen check, a release build for the current target) and for React web (format, lint, types, unit, build, bundle size, end-to-end, axe), the scope check against the approved brief, scenario tests and the shortcut-marker list. Reports PASS, FAIL or NOT RUN and never implies a skipped check passed. Invoked by fsdevops after a build and before delivery.
---

# FSDevOps QA

Verify; do not fix while gating. Report first, then fix in the router's fix loop.

## 1. Mechanical gate
Follow the recipe `references/qa_gate.md` (inputs: dir, target `windows|apk|appbundle|web|ios|none`, optional fix). Before the gate, format changed Dart files (required step, recipe `references/format_dart.md`). It runs at the workspace root (or package): `flutter pub get`, `dart format --output=none --set-exit-if-changed .`, `dart fix --dry-run`, `flutter analyze --fatal-infos`, `flutter test`, `build_runner` check when codegen is used, then `flutter build <target> --release` for the current target (default `windows` on Windows). The fix option runs `dart format .` and `dart fix --apply` first; review the diff. Prefer the Dart MCP server's tools (`analyze`, `run_tests`, `dart_format`) when connected; same reporting rules.

**Reporting:** every step is PASS, FAIL or NOT RUN, with tool versions. NOT RUN (no SDK, no Visual Studio, iOS on Windows) is never a pass and never "clean"; name the command that would run it.

**React web:** follow the web section of `references/qa_gate.md` instead of the Flutter commands above and in sections 3b and 4: screenshots and real clicks at desktop, 360 px and a low window (844x390); before release, gate and docs gate green, version bumped, `bun audit`, secret scan of the repo and `dist/`, release settings in `fsdevops-release/references/targets.md`.

**Plain JavaScript and extensions:** the "JavaScript gate" and "Extension checks" sections of `references/qa_gate.md`.

## 1b. Documentation gate
Follow the recipe `references/docs_gate.md` (inputs: dir, optional base ref, static-only option). Standard: `fsdevops/references/coding-standards.md` ("Documentation standard"). FAILS when `README.md` or `docs/{setup,architecture,ops}.md` is missing, `CHANGELOG.md` is not Keep a Changelog 1.1.0 (needs `## [Unreleased]`, six categories only), `docs/features/` index and files disagree or break the template, or code under `lib/` or `src/` changed against the base (default `origin/main`, then `main`) without a new `[Unreleased]` line or without a changed `docs/features/<slug>.md` for the touched feature (a new `### Changed` or `docs: none` line under `[Unreleased]` waives the feature-file part for refactors). Without git or a base the diff checks are NOT RUN (never a pass). The QA gate runs it as the `docs` step.

## 2. Scope check
Compare the diff with the approved brief. Files, packages, permissions or dependencies the plan did not ask for are scope creep. Count lines added versus removed. List every `SHORTCUT(fsdevops)` marker (`fsdevops/references/lean-coding.md`).

## 3. Scenarios
Turn each "Done when" and parity item into a check: an automated test where possible, otherwise numbered manual steps on the current target with expected results. Desktop: keyboard-only pass, window resize to the minimum width, a low window (844x390, a phone held sideways), 200% text scale.

Regression check: approved behaviours still work before release; a change to an approved feature the request does not name is FAIL.

## 3b. Screenshot check (UI changes)
Shoot the changed screens at phone and desktop size and look at them (`fsdevops-design/references/visual-qa.md`, "Shoot, fix, re-shoot"). Overflow, clipping or a broken layout is FAIL with the image path; no images is NOT RUN. QA reports; the fix and re-shoot run in the router's fix loop.

## 4. Pre-release
Before `fsdevops-release`: gate green on the release target, version bumped, `[Unreleased]` moved into the version in `CHANGELOG.md`, docs gate green, release-only platform settings checked (the "Release-only differences" table of the platform how-to in `fsdevops-build/references/`: permissions in the main Android manifest, iOS usage strings, macOS entitlements, MSIX capabilities, web CORS and base href; FAIL when a used permission is missing), no debug flags, no `print`, secret scan and dependency audit run (NOT RUN if the tool is missing).

Agent-built change: the tests named in the issue must exist and pass before the merge gate (`${CLAUDE_PLUGIN_ROOT}/skills/fsdevops/references/factory-workflow.md`).

Finish with a scratchpad: the gate table, scope findings, scenario results.
