# Stacks

## Detection order
1. `pubspec.yaml` containing a `flutter:` dependency → **Flutter**. A root `pubspec.yaml` with `workspace:` is a pub workspace; detect per package.
2. `pubspec.yaml` without Flutter → **Dart** package or CLI: use the rules in `flutter/architecture.md` that are not UI-specific.
3. `package.json` with a `react` dependency and none of `next`, `react-native`, `expo` → **React web** (`web-react-stack.md`). Next.js → **plan only**. React Native, browser extensions (`manifest.json` with `manifest_version`), other `package.json` projects, `go.mod`, `Cargo.toml`, `pyproject.toml` → **not supported yet**. Say so, offer an architecture plan only, never guess the stack's standards. A Flutter `pubspec.yaml` beside a React `package.json`: Flutter wins.
4. Empty folder → ask which stack only if the user did not say; default platform is desktop; the plan step asks the tech once per piece of work (Flutter for desktop and mobile; React + TypeScript suggested or Flutter for web).

## Supported
| Platform | Build skill | Tech and shared doc | Gate | Release (`fsdevops-release`) |
|---|---|---|---|---|
| Desktop | `fsdevops-desktop-build` | Flutter (`flutter/`) | Flutter gate | Windows, macOS, Linux targets |
| Mobile | `fsdevops-mobile-build` | Flutter (`flutter/`) | Flutter gate | Android, iOS targets |
| Web | `fsdevops-web-build` | React + TypeScript (`react/`, `typescript.md`) or Flutter (`flutter/`) | web gate or Flutter gate | web targets |
| Browser extension | coming | plan only | (none) | (none) |

## Adding a stack (maintainers)
A build skill is a platform; a tech is a shared doc. For a new platform add `skills/fsdevops-<platform>-build/`; for a new tech add `references/<tech>/` (or one file) and point the platform skills to it, never copying. Add a gate section in `fsdevops-qa` (and a `qa_gate.md` recipe), a target section in `fsdevops-release`, links in `official-docs.md`, a row above, router cases and evals. Shared skills (architect, maintainer, reviewer, security, performance, devops) gain only a short per-stack reference, never a rewrite.
