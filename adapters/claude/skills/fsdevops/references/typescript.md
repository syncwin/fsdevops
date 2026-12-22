# TypeScript

Used by every TypeScript build skill. Existing project settings win; tighten them only with the user's yes.

## Strict settings
- `tsconfig.json`: `strict`, `noEmit`. A bundler does not replace the type check, so `typecheck` is its own gate step.
- Declare module types for imports TypeScript cannot read (for example `*.module.css`).
- No `any` to silence an error: narrow `unknown`, or validate at the boundary.

## Lint and format
- `eslint.config.js` (flat, `defineConfig`): ESLint recommended, typescript-eslint `recommendedTypeChecked` with `parserOptions.projectService: true`, and `eslint-config-prettier/flat` last. Ignore `dist/`.
- React adds the react-hooks recommended preset and `jsx-a11y` flat recommended (give it `files` and browser globals). Keys that worked in our sample app: `reactHooks.configs.flat.recommended`, `jsxA11y.flatConfigs.recommended`.
- Check peer ranges before taking the newest major. On 2026-12-23 `eslint-plugin-jsx-a11y` needed ESLint 9 and `typescript-eslint` needed TypeScript below 6.1.
- Prettier runs on its own, never as a lint rule.

## Moving from JavaScript, file by file
1. Add TypeScript with `allowJs`, so both kinds build together; get a green baseline first.
2. Rename one file at a time, shared leaf files first, then their importers.
3. Type the file fully and keep behaviour the same; no rewrite in the same change.
4. Run types, lint and tests after each file; commit in small steps.
5. When no `.js` is left, remove `allowJs`. Record what remains in `docs/`.
