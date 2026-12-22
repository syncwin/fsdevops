# Foundations

Choices: `../web-react-stack.md`. This file says how to set them up.

## Layout
```
src/
  index.html  main.tsx        entry
  routes/                     router, providers, root error boundary, layout
  features/<slug>/            screens, hooks and tests of one feature
  components/{atoms,molecules,organisms,templates}  shared parts (inventory: docs/components.md)
  lib/                        api client, auth, errors, config
  styles/tokens.css           the one token file
e2e/                          Playwright tests
build.ts                      production build
scripts/                      preview server, size check
```

## Routing
- Data mode: `createBrowserRouter` plus `RouterProvider` (from `react-router/dom` in version 8). Framework mode needs Vite, so it is not the default.
- Split each feature route with the route object's `lazy` property in function form: `lazy: async () => ({ Component: (await import("./page")).Page })`. The object form changed the shared route array in our sample app, so a second router (tests) answered 404.
- A root `ErrorBoundary` is required; add one per route where a failure should not replace the whole page. Read the error with `useRouteError`; show plain text and a way back, never a stack trace.
- A catch-all route shows "not found".

## Package scripts
The gate runs these names; a missing script is NOT RUN. New apps always commit a Bun lockfile.

| Script | Does |
|---|---|
| `dev` | Bun dev server on the HTML entry |
| `format`, `format:check` | `prettier --write .`, `prettier --check .` |
| `lint` | `eslint .` |
| `typecheck` | `tsc --noEmit` |
| `test` | `bun test src` (so Bun skips `e2e/`) |
| `build` | `bun run build.ts` |
| `preview` | `scripts/preview.ts`: serves `dist/`, unknown paths return `index.html` |
| `size` | `scripts/size.ts`: exits non-zero above the PRD budget |
| `e2e`, `a11y` | Playwright journeys; Playwright with axe |

## Build
The `bun build` command runs no plugins, so production uses a script:
```ts
import tailwind from "bun-plugin-tailwind"; // Tailwind apps only

const result = await Bun.build({
  entrypoints: ["./src/index.html"],
  outdir: "./dist",
  splitting: true, // off by default; lazy routes need it
  minify: true,
  publicPath: "/",
  env: "PUBLIC_*",
  define: { "process.env.NODE_ENV": JSON.stringify("production") },
  plugins: [tailwind],
});
if (!result.success) { console.error(result.logs); process.exit(1); }
```
Empty `dist/` first and copy hosting files (for example `_headers`) into it. Reload a deep link in the preview to prove asset paths. For the dev server, `bunfig.toml` `[serve.static]` holds the same plugin and `env = "PUBLIC_*"`. Lazy routes split into their own chunks under Bun 1.4.3 in our sample app; still check that `dist/` has more than one chunk. Keep the `NODE_ENV` define: `minify` alone left development code in the bundle.

Tailwind apps also set `[install] peer = false` in `bunfig.toml` and list the peers they need themselves: `bun-plugin-tailwind` has a peer dependency on `bun`, so a default install can put another Bun version in `node_modules` and the scripts then use it.

## TypeScript, lint, format
Settings, lint and Prettier rules: `../typescript.md`.

## Naming
Match the project first. New apps: components `PascalCase.tsx`, hooks `useThing.ts`, other files and feature folders lowercase with hyphens. One public component per file.

## Config
Public values only, as `PUBLIC_*`, read in one `lib/config.ts` that validates them with zod. Commit `.env.example`; never commit real env files. Write each variable literally (`process.env.PUBLIC_API_URL`): Bun does not inline `process.env` read indirectly, for example passed as an object (Bun "HTML and static sites", `../official-docs.md`).

## Vite fallback
Only when Bun cannot do something the app needs. Write the reason in the PRD decisions first. Vite does not type check either, so the gate is unchanged.
