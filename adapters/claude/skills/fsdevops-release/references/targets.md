# Targets

## Windows (first)
- Build: `flutter build windows --release` → `build/windows/x64/runner/Release/` (exe + DLLs + `data/`). Ship the whole folder.
- Simple distribution: zip the Release folder (portable) or an installer built with a tool the user picks (for example Inno Setup).
- MSIX / Microsoft Store: follow the official "Build and release a Windows app" page (`official-docs.md`); the common route is the `msix` package (`dart run msix:create`) configured in `pubspec.yaml` (`msix_config`), signed with the user's certificate. Ask before adding the package.
- Unsigned builds trigger SmartScreen warnings; tell the user.

## Android
- `flutter build appbundle --release` for Play; `flutter build apk --release` for direct installs and F-Droid.
- Signing: `key.properties` (git-ignored) pointing at the user's keystore; `android/app/build.gradle(.kts)` reads it.
- Play internal testing track first. F-Droid: FOSS flavor without proprietary SDKs, reproducible build from a public repo.

## iOS
- Needs macOS: `flutter build ipa`, upload to TestFlight. On Windows use a cloud macOS service the user picks; mark local iOS steps NOT RUN.

## Web (Flutter)
- `flutter build web --wasm --release` → `build/web/`; deploy as static files (for example Cloudflare Pages). Set the base href if not served at `/`.

## Web (React)
- Build: `bun run build` → `dist/`, from a clean checkout; record size. Deploy as static files on the host the user picks.
- SPA fallback: unknown paths must return `index.html`. On Cloudflare Pages that happens when there is no top-level `404.html`; test a deep link and a missing asset.
- Headers: CSP and the rest from `fsdevops-security/references/web.md` (Cloudflare Pages: a `_headers` file in the output folder). Check them on the deployed URL.
- Preview first: deploy a preview, run the main journeys on it. Preview URLs may be public by default; no real data, and tell the user.
- Rollback: know the previous good deployment and the host's rollback step before going live; keep API changes compatible with it.
- Every deploy, preview included, needs the user's yes.

## Browser extension (Chrome Web Store)
Sources: developer.chrome.com/docs/webstore/publish, /update, /program-policies.
- Raise `version` in `manifest.json`; build from a clean checkout; zip the contents of the package folder (`manifest.json` at the zip root; 2 GB max); run the gate's extension checks on it.
- Dashboard: listing, privacy fields (single purpose, a reason per permission), distribution, test instructions. Any user data handled needs an accurate privacy policy linked there, plus the Limited Use statement on your site.
- The developer account needs 2-Step Verification. Submission is reviewed; publishing can be deferred (then 30 days to publish).
- Update: full zip with a higher version, new review. An added permission prompts users. Partial (staged) rollout needs more than 10,000 users.
- Rollback: know the dashboard's rollback step before publishing; a fix otherwise ships as a higher version.
- Upload and publish are manual steps for the user unless they ask otherwise, each with their yes.
