# Foundations

Choices: `fsdevops/references/web-react-stack.md`. This file says how to set them up.

## Layout
```
src/
  index.html  main.tsx        entry
  app/                        router, providers, root error boundary, layout
  features/<slug>/            screens, hooks and tests of one feature
  components/{atoms,molecules,organisms,templates}  shared parts (inventory: docs/components.md)
  lib/                        api client, auth, errors, config
  styles/tokens.css           the one token file
e2e/                          Playwright tests
build.ts                      production build
scripts/                      preview server, size check
```

## Routing
- Data mode: `createBrowserRouter` plus `RouterProvider`. Framework mode needs Vite, so it is not the default.
- Split each feature route with the route object's `lazy` property.
- A root `ErrorBoundary` is required; add one per route where a failure should not replace the whole page. Read the error with `useRouteError`; show plain text and a way back, never a stack trace.
- A catch-all route shows "not found".

## Package scripts
The gate runs these names; a missing script is NOT RUN.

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
| `test:e2e`, `test:a11y` | Playwright journeys; Playwright with axe |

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
Empty `dist/` first and copy hosting files (for example `_headers`) into it. Reload a deep link in the preview to prove asset paths. For the dev server, `bunfig.toml` `[serve.static]` holds the same plugin and `env = "PUBLIC_*"`. Whether Data mode lazy routes split cleanly under Bun is unverified by official docs: check `dist/` has more than one chunk.

## TypeScript, lint, format
- `tsconfig.json`: `strict`, `noEmit`. Bun does not replace the type check, so `typecheck` is its own gate step.
- `eslint.config.js` (flat, `defineConfig`): ESLint recommended, typescript-eslint `recommendedTypeChecked` with `parserOptions.projectService: true`, the react-hooks recommended preset, `jsx-a11y` flat recommended (give it `files` and browser globals), and `eslint-config-prettier/flat` last. Ignore `dist/`. Confirm the preset key names in the installed packages' docs.
- Prettier runs on its own, never as a lint rule.

## Naming
Match the project first. New apps: components `PascalCase.tsx`, hooks `useThing.ts`, other files and feature folders lowercase with hyphens. One public component per file.

## Config
Public values only, as `PUBLIC_*`, read in one `lib/config.ts` that validates them with zod. Commit `.env.example`; never commit real env files.

## Vite fallback
Only when Bun cannot do something the app needs. Write the reason in the PRD decisions first. Vite does not type check either, so the gate is unchanged.
