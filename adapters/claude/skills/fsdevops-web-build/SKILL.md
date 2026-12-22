---
name: fsdevops-web-build
description: Use when the user asks directly for web app structure, routing, state, forms, styling or testing questions - React + TypeScript or Flutter web. Web build skill of Full-Stack DevOps. Creates new web apps and adds modules or features. Invoked by fsdevops after an approved PRD. Not for Next.js, React Native or browser extensions.
---

# FSDevOps Web Developer

The approved PRD is the whole scope; write less by `fsdevops/references/lean-coding.md` and mark `shortcut:` notes. Research first (router's Official first rule; links in `fsdevops/references/official-docs.md`).

## Tech
Asked by `fsdevops-plan` (Questions). Next.js and server rendering: plan only. React Native: not supported. Browser extensions: coming, plan only.

## Flutter web
Follow `fsdevops/references/flutter/architecture.md` (rules, scaffold, features). Format changed Dart files (`fsdevops-qa/references/format_dart.md`, required), run `flutter run -d chrome`, then hand to `fsdevops-qa`.
- `flutter build web --wasm --release` (skwasm with CanvasKit fallback). Expect a multi-MB first load and no real SEO; keep marketing pages separate.

## React + TypeScript
Tool choices live in `fsdevops/references/web-react-stack.md`: read it first.

### New app
1. Toolchain: `bun --version`, `node --version` (Playwright needs Node). Missing: `fsdevops-ci`; ask before installing.
2. Take the styling choice from the PRD; missing: ask through `fsdevops-plan` (options: `fsdevops/references/web-react-stack.md`).
3. In an empty folder follow `fsdevops/references/react/foundations.md`. Install with `bun add`; commit the lockfile.
4. Documentation standard files (`fsdevops/references/coding-standards.md`): `README.md`, `CHANGELOG.md` at 0.0.1, `docs/` setup, architecture, ops, the `docs/features/` index and `docs/components.md`.
5. Foundations before features, each tested: tokens, then API client, auth, error boundary and async states, then the test setup.
6. `bun run dev`, then `fsdevops-qa`.

### New feature or module
0. Search for a component to reuse first (`fsdevops-design/references/design-system.md`, "Reuse before building"). A duplicate blocks.
1. Detect (`fsdevops-plan`): the existing package manager, bundler, router, state, styling and test libraries win. Never add a second one.
2. Add `src/features/<slug>/`, a lazy route, tests, `docs/features/<slug>.md` and its index row. Each change adds an `[Unreleased]` line.
3. Builder or generator owned paths: `fsdevops/references/ownership.md`.
4. Run the format script before the gate.

### Every screen
- All states: loading, empty, error with Retry, offline where data comes from a network, saved, disabled, long text.
- Keyboard only and screen reader pass (`fsdevops/references/accessibility.md`); focus moves on route change.
- At 360 px wide, do the main tasks with real clicks: no sideways scroll, nothing unreachable. A screenshot alone does not count.
- Anything in the bundle is public: client code reads only `PUBLIC_*` values (`fsdevops-security/references/web.md`).

## Release-only differences
| Target | Check | Where |
|---|---|---|
| Web | API hosts allow the app origin (CORS); the hosting path matches `--base-href` (Flutter) or `publicPath` in the build script (React; under a sub-path also the router's `basename`) | server config, build command |

## Shared docs (`fsdevops/references/`)
| File | Read it for |
|---|---|
| `react/foundations.md` | Folders, routing, scripts, build, config, Vite fallback |
| `react/components.md` | Atomic design in React, tokens, the three styling options |
| `react/data.md` | API, auth, server and client state, forms, errors, offline |
| `react/testing.md` | Unit, component, end-to-end and axe tests, size check |
| `typescript.md` | Strict settings, lint, moving from JavaScript |

Finish with a scratchpad: platform, tech, what changed, check results, open items.
