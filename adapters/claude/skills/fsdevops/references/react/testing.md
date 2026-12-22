# Testing

Every behaviour change has a test; a bug gets a failing test first.

## Unit and component (`bun test`)
- `bun test` has no DOM by default: preload `@happy-dom/global-registrator` (or set the DOM environment) in `bunfig.toml` `[test]`, as the Bun DOM page describes. Use two preload files in this order: one only registers the DOM; the next imports Testing Library and calls `cleanup()` after each test, because Testing Library needs a document when it is imported.
- Testing Library with `user-event`: call `userEvent.setup()` in the test before render; prefer it over `fireEvent`.
- Query by role and name first, then label, placeholder, text; test id last. `getBy` throws, `queryBy` proves absence, `findBy` waits.
- Test behaviour, not internals. Cover each async state, including offline with nothing cached.
- Files: `*.test.ts(x)` beside the code.

## End to end (`e2e`)
- Playwright, which runs on Node, not Bun. No Node: NOT RUN.
- `webServer` in the config runs `bun run build && bun run preview`, so tests hit the built app.
- Cover the main journeys, a reload of a deep link, an unknown path, an API failure and offline.
- Add a 360 px viewport project that clicks through the main tasks, and a keyboard-only journey.

## axe (`a11y`)
`@axe-core/playwright` on each main screen and on open dialogs and error states, in light and dark. Any violation fails. axe finds only part of the problems: keyboard and screen reader passes stay manual, and a pass not done is NOT RUN.

## Size (`size`)
Measure compressed JavaScript and CSS in `dist/`, initial load and total, against the budget written in the PRD. Exit non-zero above it. No budget in the PRD: ask; do not invent one.

Finish with `fsdevops-qa`: the gate runs these in its fixed order.
