---
name: fsdevops-ci
description: Use when the user asks about setup, "flutter doctor" problems, flavors or CI. DevOps role skill of Full-Stack DevOps. Sets up and checks the toolchain (Flutter SDK, Visual Studio C++ workload for Windows desktop, Android SDK and a physical device, Dart MCP server), flavors and per-environment config, and GitHub Actions CI that runs the same gate as fsdevops-qa.
---

# FSDevOps CI

## Toolchain (Windows first)
React web: check `bun --version` and `node --version` (Playwright), install with `bun ci`, and run the web gate and `bun audit` in CI; the Flutter items below do not apply.

1. Flutter SDK on PATH: `flutter --version`; `flutter doctor -v`. Install location is the user's choice; ask before installing anything.
2. Windows desktop: Visual Studio (not VS Code) with "Desktop development with C++" (`Microsoft.VisualStudio.Workload.NativeDesktop`); then `flutter devices` lists `windows`. A Build Tools-only install with that workload also works for CLI builds.
3. Android: Android SDK + platform-tools; on low-end PCs use a physical phone (USB or wireless debugging) instead of the emulator. `flutter doctor --android-licenses`.
4. Dart MCP server: `claude mcp add --transport stdio dart -- dart mcp-server` (the plugin's `.mcp.json` declares it). Needs Dart 3.9+.
5. Report each item PASS / FAIL / NOT RUN.

## Config and flavors
- Per-environment values: `--dart-define-from-file=config/<env>.json` (git-ignored real files, committed `*.example.json`).
- Flavors only when builds really differ (for example a store build with proprietary push and a FOSS build without): Android product flavors + a Dart entry point per flavor (official flavors page).

## CI (`references/ci.md`)
GitHub Actions running the same gate. It never replaces local build and release (`fsdevops-release`).

## Cloud resources
- Use signed-in command-line tools first.
- Confirm new resource names with the user before creating them.
- Before deleting a cloud service, check its domains, routes and the apps that use it.

Commands for the user follow `fsdevops-release`, "Every release", step 7.

Finish with a scratchpad: toolchain table, config, CI status.
