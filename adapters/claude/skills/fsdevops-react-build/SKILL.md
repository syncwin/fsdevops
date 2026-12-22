---
name: fsdevops-react-build
description: Use when the user asks directly for React or TypeScript web app structure, routing, state, forms, styling or testing questions. React web build skill of Full-Stack DevOps. Creates new React + TypeScript single-page apps and adds features to existing ones - Bun toolchain, React Router, TanStack Query, Zustand, one styling choice with one token file, shared component inventory, accessibility and end-to-end checks. Invoked by fsdevops after an approved PRD. Not for Next.js, React Native or browser extensions, and not for Flutter web (that is fsdevops-flutter-build).
---

# FSDevOps React Developer

The approved PRD is the whole scope; write less by `fsdevops/references/lean-coding.md` and mark `shortcut:` notes. Stack choices live in one place, `fsdevops/references/web-react-stack.md`: read it first. Research before building: apply the router's Official first rule; links are in `fsdevops/references/official-docs.md`.

## Scope
Client-rendered React + TypeScript web apps. Next.js and server rendering: plan only. React Native: not supported. Browser extensions: not covered.

## New app
1. Check the toolchain: `bun --version`, `node --version` (Playwright needs Node). Missing: `fsdevops-ci`; ask before installing.
2. Take the styling choice from the PRD (Tailwind, Material UI or custom CSS). Missing: ask through `fsdevops-plan`. One per app, never mixed.
3. Set up in an empty folder by following `references/foundations.md`: layout, package scripts, dev server, build script, TypeScript and lint config. Install with `bun add`, which pins what was resolved in the lockfile; commit the lockfile.
4. Write the documentation standard files (`fsdevops/references/coding-standards.md`): `README.md`, `CHANGELOG.md` at 0.0.1, `docs/` setup, architecture, ops, the `docs/features/` index and `docs/components.md`.
5. Foundations before features, each tested: token file (`references/components.md`), then API client, auth, error boundary and async states (`references/data.md`), then the test setup (`references/testing.md`).
6. Run `bun run dev`, then hand to `fsdevops-qa`.

## New feature or module
0. Before writing any component, search for one to reuse (`fsdevops-design/references/design-system.md`, "Reuse before building"; the inventory is `docs/components.md`). A duplicate blocks.
1. Detect (`fsdevops-plan`): the existing package manager, bundler, router, state, styling and test libraries win, even when they differ from the standard. Never add a second one.
2. Add `src/features/<slug>/`, register a lazy route, add tests and `docs/features/<slug>.md` plus its index row. Every code change adds an `[Unreleased]` line and updates its feature file.
3. Builder or generator owned paths: follow `fsdevops/references/ownership.md`.
4. Run the format script before the gate.

Reusable parts follow atomic design (`references/components.md`).

## Every screen
- Design all states: loading, empty, error with Retry, offline where data comes from a network, saved, disabled, long text.
- Keyboard only and screen reader pass (`fsdevops/references/accessibility.md`): native elements first, visible focus, focus moves on route change.
- At 360 px wide, do the main tasks with real clicks: no sideways scroll, nothing covered or unreachable. A screenshot alone does not count.
- Secrets never reach the browser: anything in the bundle is public. Only `PUBLIC_*` values may be read by client code (`fsdevops-security/references/web.md`).

## References
| File | Read it for |
|---|---|
| `references/foundations.md` | Folders, routing, scripts, build, config, Vite fallback |
| `references/components.md` | Shared components, tokens, the three styling options |
| `references/data.md` | API, auth, server and client state, forms, errors, offline |
| `references/testing.md` | Unit, component, end-to-end and axe tests, size check |

End with a scratchpad listing new files, gate-relevant command results and what is still open.
