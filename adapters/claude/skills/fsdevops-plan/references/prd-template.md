# PRD: <app or feature>

## Goal
One paragraph: who uses it, what job it does, what "done" looks like.

## Evidence
Rules: `fsdevops/references/factory-workflow.md`, Evidence block.

| Line | Evidence |
|---|---|
| Half-built items | |
| Already built? | |
| Related feedback | |
| Decided and open | |
| Reused parts | |
| Foundations | |
| Docs | |
| Mockups | |

## Scope
| In | Out (and when it may come) |
|---|---|

## Targets and order
1. Windows desktop  2. Android  3. iOS  4. Web (edit as agreed)

## Architecture
- Repo: pub workspace (`apps/<app>`, `packages/<prefix>_core`, `packages/<prefix>_ui`, `packages/<prefix>_<module>`), or single package for small apps.
- State: Riverpod 3. Routing: go_router. Models: freezed + json_serializable (or plain classes if under three models). Local data: drift (only if offline is in scope).
- React web instead of the Flutter lines here: `fsdevops/references/web-react-stack.md`; styling: <Tailwind | Material UI | custom CSS>; size budget for the gate: <compressed JS and CSS>.
- Module registry: yes/no; modules and their on/off source.
- Ownership: builder-owned paths, generated paths.

## Building blocks
In build order; the next block starts when the current one is built, tested and reviewed. Add rows as needed; a small job is one block.

| Block | Holds | Depends on | The user can do when finished |
|---|---|---|---|
| 1. Foundation | | none | |
| 2. Most crucial | | 1 | |
| 3. Next most crucial | | | |
| Last. Less crucial | | | |

Inside each block: bugfixes, small items, major items.

## Screens and flows
| Screen | Purpose | Data | Actions |
|---|---|---|---|

## Data and API
Endpoints or mock repositories, auth, offline behaviour.

## Non-functional
Accessibility (`accessibility.md`), i18n locales, performance budget, security notes.

## Threat model
Assets (data, keys, accounts) · entry points (inputs, deep links, network, files) · top 3 abuse cases with the control for each. Rules: `fsdevops-security`.

## Domains touched
UI / API / security / performance / devops / release.

## Done when
- [ ] Gate green on the first target (format, analyze, test, build)
- [ ] Scenarios pass: ...
- [ ] Reviewer: no Critical or Important findings

## Open questions

## Updates log
Add decisions here; never replace or rewrite the PRD unless the user asks.

| Date | Decision | Reason | Source |
|---|---|---|---|
