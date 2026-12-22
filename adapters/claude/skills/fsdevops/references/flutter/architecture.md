# Architecture

Based on the official app architecture guide (UI, logic and data layers; `../official-docs.md`) plus house rules.

## Workspace layout
```
<app>/
├─ pubspec.yaml                  # name: <app>_workspace, workspace: [apps/<app>, packages/*]
├─ analysis_options.yaml
├─ .claude/ownership.md          # when a builder or generator owns paths
├─ apps/<app>/                   # shell: main.dart, bootstrap, router, registry, platform folders
└─ packages/
   ├─ <prefix>_core/             # models, repositories, API client, local db, flags, logging
   ├─ <prefix>_ui/               # theme, tokens, shared widgets; builder-owned when a builder is used
   └─ <prefix>_<module>/         # one per module: screens, providers, routes
```
Each package's `pubspec.yaml` has `resolution: workspace`. Dependency direction: shell → modules → core and ui; modules never import each other (communicate through core).

Small app (one or two screens, no modules): a single package with `lib/src/<feature>/` folders. Move to a workspace when a second module appears.

## Module contract
```dart
abstract class AppModule {
  String get id;                       // stable, kebab-case
  String get title;                    // localized in UI, not here
  IconData get icon;
  List<RouteBase> get routes;          // go_router routes, mounted under '/<id>'
  Widget? settingsPage(BuildContext context) => null;
}
```
- The shell holds `const modules = <AppModule>[...]`.
- `enabledModuleIdsProvider` (Riverpod) reads config: a local default, then a cached remote or user value.
- The router builds from `modules.where(enabled)`; navigation lists only enabled modules.
- Extra contribution points (feed cards, search, background jobs) are added to the contract only when a second module needs them.

## Layers inside a module
- `data/`: repository implementations, DTOs.
- `domain/`: plain models and use-case functions when logic is non-trivial.
- `presentation/`: screens, widgets, providers.

## Errors and logging
Repositories return values or throw typed exceptions; providers expose `AsyncValue`; screens render loading, error (with retry) and empty states. One logger in core.

## Product decisions (user, 2026-11-06)
- One monorepo per product with shared packages: Flutter pub workspace with `apps/`, `packages/ui` (design system with a Widgetbook catalog; check it before building any widget) and `packages/core`.
- Rust via `flutter_rust_bridge` only for proven hot spots (crypto, sync, search, files); measure first.
- Python only for desktop or server helpers, never inside mobile apps.
- Public parts are published from the monorepo by a release workflow, not by separate source repos.

## Working rules
Build what the approved PRD says, nothing more: apply the lean ladder (`fsdevops/references/lean-coding.md`) and record shortcuts as `shortcut:` notes. Standards: `fsdevops/references/coding-standards.md`. Research before building: apply the router's Official first rule.

## New app scaffold
Check the toolchain: `flutter --version`, `flutter doctor -v`, `flutter devices`. Missing Windows toolchain → `fsdevops-ci`.

Scaffold by following the recipe `scaffold_app.md`, then `scaffold_modules.md` and `scaffold_docs.md` (inputs: dir, app name, prefix, modules, builder-ui yes or no). It runs `flutter create` for the shell (all platforms, org from the user) and writes the workspace, packages, module registry, router, theme, lints, an ownership file when `--builder-ui` is set, and a first widget test. It also writes the documentation standard (`README.md`, `CHANGELOG.md` at 0.0.1, `docs/` setup, architecture, ops, `docs/features/` index and one planned feature file per module; `FILL IN:` markers). Review what it wrote; it never overwrites existing files.

Fill the modules from the PRD: each module package exposes one `AppModule` ("Module contract" above).

## New feature or module
0. Before writing any widget, search for one to reuse and check the component inventory (`fsdevops-design/references/design-system.md`, "Reuse before building").
1. Detect (`fsdevops-plan`): existing state and routing libraries win, even if they differ from the defaults below. Never introduce a second state or routing library.
2. Add a module package or feature folder, register it, add routes and tests, and a feature file plus index row in `docs/features/` (`fsdevops/references/coding-standards.md`). Every code change adds an `[Unreleased]` line and updates its feature file in the same change. A feature is not done until it is complete, tested on a real target and its feature file (with Tests) is current.
3. Builder-owned paths: follow `fsdevops/references/ownership.md`.
4. Format every Dart file you created or changed (required step, recipe `fsdevops-qa/references/format_dart.md`).

## Defaults (when the project has none)
| Concern | Default | Reference |
|---|---|---|
| Repo | Pub workspace; single package for small apps | this file |
| State and DI | Riverpod 3 (`flutter_riverpod`), codegen optional | `state-and-routing.md` |
| Routing | go_router, `StatefulShellRoute` for main sections | `state-and-routing.md` |
| Theme | Material 3, `ColorScheme.fromSeed`, `ThemeExtension` tokens | `theming.md` |
| Layout | Window size classes: compact <600, medium <840, expanded >=840 | `fsdevops-design` |
| Data | Repositories; API and offline per `fsdevops-api` | `fsdevops-api` |
| Platforms | Windows first | router "Platform order" |

## Module registry (runtime on/off)
Every module implements the same contract and is listed once in the shell. The enabled set comes from config (local file, remote flags, or user settings), is cached, and is exposed as a provider. A disabled module contributes no routes, no navigation entry, no background work, and keeps its data. Details and code shape: "Module contract" above.
