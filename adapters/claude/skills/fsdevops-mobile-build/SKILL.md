---
name: fsdevops-mobile-build
description: Use when the user asks directly for Flutter mobile questions - Android or iOS app structure, state, routing, theming, permissions or devices. Mobile build skill of Full-Stack DevOps. Creates new mobile apps and adds modules or features, Android first, then iOS. Invoked by fsdevops after an approved PRD.
---

# FSDevOps Mobile Developer

Mobile apps use Flutter. Read `fsdevops/references/flutter/architecture.md` before writing code.

## Step order
1. Check `flutter doctor -v` and `flutter devices`; gaps go to `fsdevops-ci`.
2. New app: scaffold recipe `fsdevops/references/flutter/scaffold_app.md`, then fill modules.
3. Existing app: its "New feature or module" steps (architecture doc).
4. Format with the recipe `fsdevops-qa/references/format_dart.md`.
5. Run on an Android device: `flutter run -d <device>`.
6. `fsdevops-qa` gates the result.

## Devices and builds
- Prefer a physical phone over USB or wireless debugging on low-end PCs; the emulator needs a capable GPU.
- Flavors for store builds versus FOSS builds when the PRD needs both (`fsdevops-ci`).

## iOS
- Needs a Mac or a cloud macOS build service; on Windows mark iOS builds NOT RUN and name the service the user chose.

## Release-only differences
| Target | Check | Where |
|---|---|---|
| Android | `android.permission.INTERNET` (and every other permission the app uses) is in the main manifest; `flutter create` puts INTERNET only in the debug and profile manifests | `android/app/src/main/AndroidManifest.xml` |
| Android | release signing config set from env or CI secrets, not the debug key; minify or shrink rules keep reflected classes | `android/app/build.gradle(.kts)` |
| iOS | a usage description string for every protected API used (camera, photos, location, microphone and others) | `ios/Runner/Info.plist` |

Report in a scratchpad: changes, device checks, what remains.
