# Browser extension (Chrome, Manifest V3)

Popup, options and side panel pages are web pages: reuse `references/web.md` and `fsdevops/references/react/` (components, tokens, styling choice, lint, tests). Code in TypeScript follows `fsdevops/references/typescript.md`. `CD` = https://developer.chrome.com/docs

## Hard rules
- Manifest V3. All code (JavaScript and WASM) is in the package, none loaded from a server; check the built output (CD/extensions/develop/migrate/remote-hosted-code). No obfuscation; minifying is allowed.
- One narrow purpose. Unrelated functions are a separate extension (CD/webstore/program-policies/quality-guidelines).
- Fewest permissions, each with a written reason; no future-proofing (CD/webstore/program-policies/policies).
- No secrets in the package.
- Messages from pages and content scripts are untrusted input.
- State lives in `chrome.storage`, never only in memory.

## Manifest and permissions
- Keys: `permissions`, `optional_permissions`, `host_permissions`, `optional_host_permissions`, `content_scripts.matches` (CD/extensions/develop/concepts/declare-permissions).
- Prefer `activeTab` (temporary access after a user gesture, no install warning) and optional permissions. `permissions.request()` runs inside a user gesture; remove what is no longer needed (CD/extensions/develop/concepts/activeTab, CD/extensions/reference/api/permissions).
- A new permission with a warning disables the extension on update until the user accepts it (CD/extensions/develop/concepts/permission-warnings).

## Service worker (background)
- It stops after 30 s idle, when one request takes over 5 min, or a fetch response takes over 30 s. Globals are lost; Web Storage is not available (CD/extensions/develop/concepts/service-workers/lifecycle).
- Register listeners at top level, synchronously (CD/extensions/develop/concepts/service-workers/events).
- One background file; a static import needs `"type": "module"`; dynamic `import()` is not supported (CD/extensions/develop/concepts/service-workers/basics).

## Content scripts and messaging
- `matches` is required; they run in an isolated world by default, at `document_idle` (CD/extensions/develop/concepts/content-scripts).
- Treat their messages as attacker-controlled: validate shape and sender, limit privileged actions, assume data sent to them can leak, never render untrusted data as HTML (CD/extensions/develop/concepts/messaging).
- For an asynchronous reply, `return true` from `onMessage` (works everywhere). Newer docs write `browser.*` and allow a returned Promise from Chrome 148; keep what the project uses.
- Restrict `externally_connectable` and `web_accessible_resources`; HTTPS only; do sensitive work in the service worker (CD/extensions/develop/security-privacy/stay-secure).

## Storage
(CD/extensions/reference/api/storage)

| Area | Note |
|---|---|
| `local` | 10 MB, more with `unlimitedStorage` |
| `session` | 10 MB, in memory; cleared on reload, update and browser restart; hidden from content scripts by default; the area for sensitive data |
| `sync` | about 100 KB total, 8 KB per item; no sensitive data |

`local` and `sync` are readable by content scripts by default; restrict with `setAccessLevel`. When a stored shape changes, migrate old data and test it.

## Pages
- Side panel: Chrome 114+, `sidePanel` permission, `side_panel.default_path`; `sidePanel.open()` (116+) needs a user gesture (CD/extensions/reference/api/sidePanel).
- Options: `options_page`, or `options_ui` with `open_in_tab: false` (the Tabs API is not usable there) (CD/extensions/develop/ui/options-page).
- The extension-page CSP cannot be relaxed: no `unsafe-eval`, no remote scripts (CD/extensions/reference/manifest/content-security-policy).

## Build (Bun)
An existing build tool wins. Otherwise three separate builds into `dist/`, with stable file names that match the manifest:
1. HTML pages (popup, options, side panel): HTML files as entry points.
2. Background: one file (ES module only with `"type": "module"`).
3. Each content script alone: format `iife`, one self-contained file, no shared chunks.

```ts
const c = { outdir: "dist", target: "browser", sourcemap: "none" } as const;
const name = "[name].[ext]";
await Bun.build({ ...c, entrypoints: ["src/popup.html"], naming: { entry: name, chunk: name, asset: name } });
await Bun.build({ ...c, entrypoints: ["src/background.ts"], format: "esm", naming: name });
await Bun.build({ ...c, entrypoints: ["src/content.ts"], format: "iife", naming: name }); // one call per script
```

Copy `manifest.json` and static files into `dist/`. Load `dist/` unpacked (`chrome://extensions`, Developer mode).
Sources: https://bun.com/docs/bundler/html-static, https://bun.com/docs/bundler (IIFE output is marked experimental). The three-build split is not an official recipe. It worked in our sample (popup, background, one content script) loaded in Chromium with Bun 1.4 on 2026-12-24; with several pages, check that no two output files share a name.

## Testing
- Unit: keep logic free of `chrome` APIs and mock the rest (CD/extensions/how-to/test/unit-testing).
- End to end: test the built package. Playwright uses bundled Chromium only, a persistent context and `--load-extension`; branded Chrome and Edge removed the side-load flags (https://playwright.dev/docs/chrome-extensions). A popup can be opened as a tab.
- Launch that worked: `launchPersistentContext(<temp profile>, { channel: "chromium", args: ["--disable-extensions-except=<dist>", "--load-extension=<dist>"] })`. Never the user's own browser profile.
- Stop the service worker and check state survives: `worker.close()` in Puppeteer (CD/extensions/how-to/test/test-serviceworker-termination-with-puppeteer); in Playwright a CDP session with `ServiceWorker.enable`, then `ServiceWorker.stopAllWorkers`. Prove it stopped.
- Update over the older version: replace the files in the same folder while the browser runs, then reload the extension on `chrome://extensions`; saved data still loads. Replacing them between two launches left our sample broken and sent no `update` event.

## Release-only differences
| Target | Check | Where |
|---|---|---|
| Chrome Web Store | every permission is used and has a reason; no remote code in the built files; version is higher; no `.env`, keys or source maps you do not mean to ship | `manifest.json`, `dist/`, `fsdevops-release/references/targets.md` |

## Moving an extension from JavaScript to TypeScript
Steps and settings: "Moving from JavaScript" in `fsdevops/references/typescript.md`. Added for extensions:
1. Write tests for current behaviour before the first rename; change no behaviour.
2. Go file by file; after each one, build, load and use the extension.
3. The manifest points to built `.js` files, so set up the build before the first rename.
4. Keep the stored data shape. Test an update over the old version with the same extension id: saved user data and settings still load (a manifest `key` keeps the id of an unpacked build, CD/extensions/reference/manifest/key).

## Out of scope
Firefox, Safari, Manifest V2, and WXT or CRXJS as defaults. A project already using one keeps it; mark what this file does not cover as unverified.
