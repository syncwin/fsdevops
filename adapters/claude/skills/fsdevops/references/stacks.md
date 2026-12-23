# Stacks

## Detection order
1. `pubspec.yaml` containing a `flutter:` dependency → **Flutter**. A root `pubspec.yaml` with `workspace:` is a pub workspace; detect per package.
2. `pubspec.yaml` without Flutter → **Dart** package or CLI: use the rules in `flutter/architecture.md` that are not UI-specific.
3. `manifest.json` with `manifest_version` 3 → **browser extension** (`fsdevops-build/references/extension.md`). Manifest V2: not supported.
4. `package.json` with a `react` dependency and none of `next`, `react-native`, `expo` → **React web** (`web-react-stack.md`). A Flutter `pubspec.yaml` beside it: Flutter wins.
5. `index.html` with `.js` files and no framework or server dependency (with or without `package.json`) → **plain JavaScript web app** (`javascript.md`).
6. Next.js → **plan only**. React Native, Node servers, other `package.json` projects, `go.mod`, `Cargo.toml`, `pyproject.toml` → **not supported yet**. Say so, offer an architecture plan only, never guess the stack's standards.
7. Empty folder → ask which stack only if the user did not say; default platform is desktop; the plan step asks the tech (Flutter for desktop and mobile; React + TypeScript suggested or Flutter for web; TypeScript suggested for an extension).

An existing project keeps its technology without a question. Ask only when the user wants a switch or a review finds a serious problem.

## Supported
| Platform | How-to (`fsdevops-build/references/`) | Tech and shared doc | Gate | Release (`fsdevops-release`) |
|---|---|---|---|---|
| Desktop | `desktop.md` | Flutter (`flutter/`) | Flutter gate | Windows, macOS, Linux targets |
| Mobile | `mobile.md` | Flutter (`flutter/`) | Flutter gate | Android, iOS targets |
| Web | `web.md` | React + TypeScript (`react/`, `typescript.md`) or Flutter (`flutter/`) | web gate or Flutter gate | web targets |
| Web, existing plain JavaScript | `fsdevops/references/javascript.md` | JavaScript (`javascript.md`) | JavaScript gate | the project's own way |
| Browser extension (Chrome) | `extension.md` | `react/`, `typescript.md` as the project uses | web or JavaScript gate + manifest and package checks | Chrome Web Store |

## Adding a stack (maintainers)
A platform is a how-to file; a tech is a shared doc. For a new platform add `skills/fsdevops-build/references/<platform>.md` and a `Domain variants` row; for a new tech add `references/<tech>/` (or one file) and point the how-to files to it, never copying. Add a gate section in `fsdevops-qa` (and a `qa_gate.md` recipe), a target section in `fsdevops-release`, links in `official-docs.md`, a row above, router cases and evals. Shared skills (architect, maintainer, reviewer, security, performance, devops) gain only a short per-stack reference, never a rewrite.
