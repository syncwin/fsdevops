# Web React + TypeScript stack (build standard)

The single home of React stack choices; `fsdevops-build/references/web.md` and `react/` say how to apply them. An existing project's choices win. Flutter behaviour is unchanged. Same base choices as the WordPress admin app stack, minus WordPress specifics.

- **UI:** React + TypeScript, one client-rendered SPA. Talk to the backend only through a versioned JSON API (`/api/v1/...`); never bump a version in place once anything depends on it.
- **Routing:** React Router, Data mode, lazy routes, a root `ErrorBoundary`.
- **Tooling:** Bun for packages, dev server and bundler; production build through a `Bun.build` script. Vite only as a fallback, with a written reason in the PRD.
- **Styling:** asked once per app: Tailwind (default), Material UI, or custom CSS (CSS modules). Never mixed. No BEM or custom class-naming system.
- **Tokens:** one CSS file is the source of truth for all three options (Tailwind `@theme`, Material UI CSS variables, `:root`). No value defined twice.
- **Data and state:** TanStack Query for fetching and caching, Zustand for client state, `react-hook-form` + `zod` for forms and validation.
- **Lint and format:** ESLint flat config (typescript-eslint `recommendedTypeChecked`, react-hooks, jsx-a11y, eslint-config-prettier last); Prettier run on its own; `tsc --noEmit`.
- **Tests:** `bun test` with a DOM environment and Testing Library; Playwright with axe end to end. For logic where a silent bug is damaging (data, payments, destructive actions), write numbered test scenarios before building and treat them as a release gate.
- **Monorepo:** TurboRepo (or similar) only when several related products share packages (API client, UI, tokens). Development-level sharing: each product keeps its own backend, database and deployment.
- **Accessibility:** WCAG 2.2 AA, axe on every build, plus a manual pass (keyboard, screen reader, contrast) before release; non-drag alternative for drag-and-drop. See `accessibility.md`.
- **Security:** least privilege, no secrets in code, logs or the bundle (only `PUBLIC_*` values reach the browser), encryption at rest for stored credentials, `bun audit` before release, a published disclosure channel (`security.txt`). Web rules: `fsdevops-security/references/web.md`.
- **Licensing:** prefer MIT, Apache-2.0, BSD. Never AGPL. Avoid other GPL libraries unless the project itself is GPL.
- **Not covered:** Next.js and server rendering (plan only), React Native (not supported). Extensions: `fsdevops-build/references/extension.md`; existing plain JavaScript: `javascript.md`.
