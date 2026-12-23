# Recipe: mechanical QA gate (Flutter, Dart, web and extensions)

Flutter and Dart: everything up to "Web gate". By the stack from `fsdevops-plan/references/detect_project.md`: `react`: "Web gate"; `javascript`: "JavaScript gate"; `extension`: the web gate (JavaScript gate without React or TypeScript) plus "Extension checks". Flutter wins when both exist.

Do these steps with Bash and the Dart MCP server (`analyze_files`, `pub`, tests) when connected. Run at the workspace root (the folder with the root `pubspec.yaml`). Report a table: `Step | Result | Detail`, with the Flutter version line on top. Every step is PASS, FAIL or NOT RUN; NOT RUN is never a pass.

## Inputs
- `<dir>`: the project folder. Stop with "No pubspec.yaml in <dir>" when it has none.
- `target`: `windows`, `apk`, `appbundle`, `web`, `ios` or `none`. Default `windows` on Windows, otherwise `none`.
- `fix` (optional): before the steps run `dart format .` then `dart fix --apply`, and review the diff.

## Steps
Each command runs in `<dir>` with a 30 minute limit, as an argument list (no shell strings with untrusted input). Keep the last 15 output lines.

0. `flutter` not on PATH: mark `pub get`, `format`, `fix`, `analyze`, `test`, `codegen`, `build <target>` all NOT RUN ("Flutter SDK not on PATH"), still run the `docs` step (see `docs_gate.md`), and stop. Otherwise note `flutter --version` (first line).
1. `pub get`: `flutter pub get`. PASS when exit 0.
2. `format`: `dart format --output=none --set-exit-if-changed .`. PASS when exit 0.
3. `fix (dry run)`: `dart fix --dry-run`. FAIL when exit is not 0, or when the output has a "proposed fixes" line whose count does not start with `0`.
4. `analyze`: `flutter analyze --fatal-infos`. PASS when exit 0.
5. `test`: look for `*_test.dart` files (ignore `.dart_tool`). None: FAIL ("no *_test.dart files"). Otherwise `flutter test`; PASS when exit 0.
6. `codegen`: if the root `pubspec.yaml` or any workspace `pubspec.yaml` (ignore `.dart_tool`) mentions `build_runner`, run `dart run build_runner build --delete-conflicting-outputs`; PASS when exit 0. Otherwise PASS with "not used".
7. `docs`: follow `docs_gate.md` (same folder). Its FAIL lines make this step FAIL (show up to 3). All static checks pass but the diff checks are NOT RUN: report NOT RUN with "(static checks passed)".
8. `build <target>`:
   - `none`: NOT RUN ("--target none").
   - `ios` not on macOS: NOT RUN ("needs macOS or a cloud macOS build").
   - `windows` not on Windows: NOT RUN ("needs Windows").
   - Otherwise find the app folder: the first `pubspec.yaml` (sorted, ignoring `.dart_tool`) whose folder has `lib/main.dart`; else the root. There run `flutter build <target> --release` (add `--wasm` for `web`). PASS when exit 0; FAIL shows the last 5 lines.

Overall: FAIL if any step FAILs. A failed run is reported as is; never fix while gating (fixes happen in the router's fix loop). Prefer the Dart MCP tools when connected, with the same reporting rules.

## Web gate
Inputs: `<dir>`, `target` (only `none` matters: it skips the build). No web `fix` option: it is NOT RUN ("Flutter only; run the project's own fix scripts"). Package manager: from the lockfile, else `packageManager` in `package.json`, else npm; note its `--version`. The gate installs nothing. Each step is `<pm> run <script>` in `<dir>` with a 30 minute limit; keep the last lines.

**A missing script or tool is NOT RUN, never a pass**: no such script, package manager not on PATH, exit 127 or 9009, or "is not recognized as an internal or external command".

In this order:

| Step | Script | Extra rule |
|---|---|---|
| 1. format | `format:check` | |
| 2. lint | `lint` | |
| 3. types | `typecheck` | a successful build does not prove types |
| 4. unit | `test` | |
| 5. build | `build` | `--target none`: NOT RUN |
| 6. bundle size | `size` | NOT RUN without a passing build |
| 7. e2e | `e2e` | |
| 8. axe | `a11y` | |

PASS is exit 0; any other exit is FAIL (show the last 5 lines). Then, last, `docs`: follow `docs_gate.md`, reported as in the Flutter `docs` step.

Overall: FAIL if any step FAILs. List NOT RUN steps in the verdict; never fix while gating.

## JavaScript gate
Same table and rules as the web gate, run even without `package.json`. Project scripts first; without a script:

| Step | Without a project script |
|---|---|
| syntax (first, always) | `node --check <file>` for each own `.js`, `.mjs`, `.cjs` file (skip `node_modules`, `build`, `dist`, `*.min.js`). Node missing, or an import or export error only because a browser module was read as CommonJS: NOT RUN |
| unit | `node --test` when test files exist (`*.test.js`, `*-test.js`, `*_test.js`, `test-*.js`, `test.js`, a `test/` folder; `.mjs`, `.cjs` too); else NOT RUN |
| format, lint, types, build, e2e, axe | NOT RUN |

No bundle size step without a `size` script.

## Extension checks
Package folder: `dist/` when it has `manifest.json`, else the manifest's folder. A `build` script with no built `dist/`: package contents is NOT RUN.

| Step | FAIL when |
|---|---|
| manifest | invalid JSON, `manifest_version` is not 3, or `name` or `version` is missing. List `permissions` and `host_permissions` in the detail; each needs a written reason in the brief |
| package contents | a file the manifest names (service worker, content scripts, popup, options, side panel) is missing; a `.env*` (except `.env.example`), `.pem` or `.key` file is inside; `node_modules` or `.git` is inside `dist/`; an HTML page loads a script from `http(s):` |

End to end is the project's `e2e` script (loads the built package); none: NOT RUN.
