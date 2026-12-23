---
name: fsdevops-release
description: Use when the user asks directly for packaging or publishing questions. Release stage of Full-Stack DevOps. Versions, changelogs, builds and packages apps for each target - Windows (release folder, MSIX, installer, Microsoft Store), Android (APK, App Bundle, Play internal testing, F-Droid), iOS (TestFlight via a Mac or cloud build), web (Flutter, React or plain JavaScript) and Chrome extensions - with signing handled only through the user's own keys. Invoked by fsdevops at the ship step.
---

# FSDevOps Release

## Every release
Extension: the version is `version` in `manifest.json`; steps in `references/targets.md`. Plain JavaScript: `fsdevops/references/javascript.md`, "Release". The Flutter-only items below do not apply to either.
React web: the version is `version` in `package.json`, settings and steps are in `references/targets.md` ("Web (React)"); the Flutter-only items below (build number, `pubspec.yaml`, platform permissions) do not apply.

1. Pre-release check (`fsdevops-qa` §4) green on the release target, **security gate** passed: reviewer security lens has no Critical or Important findings, secret scan and dependency audit run (or NOT RUN, named), `fsdevops-security` §Secure by default satisfied.
2. Version: `version: X.Y.Z+N` in the app's `pubspec.yaml` (semver for X.Y.Z, build number N always increases).
3. `CHANGELOG.md`: move `[Unreleased]` into `## [X.Y.Z] - date` (keep a fresh empty `[Unreleased]` on top); categories Added / Changed / Deprecated / Removed / Fixed / Security. Feature files and index: Status, Since, Updated and History match X.Y.Z. Pre-1.0 = beta; `1.0.0` only when the owner says. Standard: `fsdevops/references/coding-standards.md`.
4. Release-only settings checked for the target ("Release-only differences" in the how-to file under `fsdevops-build/references/`). Debug builds hide some platform settings; a feature that works in `flutter run` can fail in a release build (source: docs.flutter.dev deployment and platform setup pages). Check that permissions, entitlements and usage strings match what the app uses. A missing one is a release blocker.
5. Build, package and release locally by default (also when CI is blocked; never depend on hosted CI alone). Install a test build on the owner's device only when the live server matches the calls it makes; otherwise deploy server and app together, or stop and ask. Record artifact paths and sizes; smoke-test the release artifact itself (network call, each permission-gated feature), not only a debug run.
6. Publishing, uploading, tagging or pushing needs the user's explicit yes for that action.
7. Commands handed to the user are complete (ready to paste) and name the shell.

## Targets (`references/targets.md`)
Windows, Android, iOS, Flutter web, React web, Chrome extension: commands, packaging and signing.

## Signing
Keys and certificates belong to the user. Never create, store or commit them in the repo; reference them via environment variables or CI secrets and give the user the steps. Release artifacts are signed with those keys and shipped with a SHA-256 checksum file; build from a clean checkout of the tagged commit.

Finish with a scratchpad: version, artifacts, what was published (or waiting for a yes).
