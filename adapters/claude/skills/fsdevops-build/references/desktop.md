# Desktop

Desktop apps use Flutter: Windows first, also macOS and Linux. Working rules, defaults and the module registry: `fsdevops/references/flutter/architecture.md` (read first).

## New app
1. Toolchain: `flutter --version`, `flutter doctor -v`, `flutter devices`. No Windows toolchain: `fsdevops-ci`.
2. Scaffold with `fsdevops/references/flutter/scaffold_app.md` (it leads to the other two recipes).
3. Fill the modules from the PRD (one `AppModule` each).
4. Format changed Dart files: `fsdevops-qa/references/format_dart.md` (required).
5. Run on the first target: `flutter run -d windows`.
6. Hand to `fsdevops-qa`.

## New feature or module
Follow "New feature or module" in `fsdevops/references/flutter/architecture.md`.

## Windows desktop
- Toolchain: Visual Studio with "Desktop development with C++" (`Microsoft.VisualStudio.Workload.NativeDesktop`), then `flutter doctor -v` and `flutter devices` must list `windows` (official setup page).
- Run `flutter run -d windows`; build `flutter build windows --release` (output under `build/windows/x64/runner/Release/`).
- Desktop UX: keyboard shortcuts (`Shortcuts`/`Actions`), hover states, right-click menus (`MenuAnchor`), resizable layouts down to a minimum width, scroll bars visible, text selectable where useful.
- Window title, size and minimum size: set in `windows/runner/main.cpp` and `win32_window.cpp`; add a window-management package only when runtime control is required (user's OK).
- System tray, auto-start and file associations: only when the PRD asks; each needs a package or native code and the user's OK.
- Packaging and release: `fsdevops-release`.

## Release-only differences
| Target | Check | Where |
|---|---|---|
| macOS | network client (and any other) entitlement in both Debug and Release entitlement files; the sandbox blocks network calls otherwise | `macos/Runner/*.entitlements` |
| Windows | when packaging as MSIX, declare the capabilities the app uses (for example internetClient) | packaging config |
