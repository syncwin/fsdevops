# Stacks

## Detection order
1. `pubspec.yaml` containing a `flutter:` dependency → **Flutter**. A root `pubspec.yaml` with `workspace:` is a pub workspace; detect per package.
2. `pubspec.yaml` without Flutter → **Dart** package or CLI: use `fsdevops-flutter-build` rules that are not UI-specific.
3. `package.json` with a `react` dependency and none of `next`, `react-native`, `expo` → **React web** (`web-react-stack.md`). Next.js → **plan only**. React Native, browser extensions (`manifest.json` with `manifest_version`), other `package.json` projects, `go.mod`, `Cargo.toml`, `pyproject.toml` → **not supported yet**. Say so, offer an architecture plan only, never guess the stack's standards. A Flutter `pubspec.yaml` beside a React `package.json`: the folder the request touches decides; Flutter web is Flutter.
4. Empty folder → ask which stack only if the user did not say; default to Flutter for "app", "desktop app", "mobile app"; for "web app" ask Flutter web or React.

## Supported
| Stack | Build skill | Gate | Release |
|---|---|---|---|
| Flutter (Windows, Android, iOS, web, macOS, Linux) | `fsdevops-flutter-build` | `fsdevops-qa` → Flutter gate | `fsdevops-release` → Flutter targets |
| React + TypeScript web | `fsdevops-react-build` | `fsdevops-qa` → web gate | `fsdevops-release` → web (React) target |

## Adding a stack (maintainers)
Add `skills/fsdevops-<stack>/` with its references, a gate section in `fsdevops-qa` (and a `qa_gate.md` recipe), a target section in `fsdevops-release`, links in `official-docs.md`, a row above, and evals. Shared skills (architect, maintainer, reviewer, security, performance, devops) gain only a short per-stack reference, never a rewrite.
