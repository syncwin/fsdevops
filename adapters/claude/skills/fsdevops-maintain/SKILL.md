---
name: fsdevops-maintain
description: Use when the user asks directly for safe-change or upgrade questions. Change stage for existing app code in Full-Stack DevOps. Fixes bugs, refactors, upgrades Flutter, Dart, React and packages, and migrates state, routing or data layers without breaking behaviour, respecting paths owned by visual builders or code generators. Covers reading before changing, parity lists, small diffs, migrations and rollback. Invoked by fsdevops after an approved change brief.
---

# FSDevOps Maintain

## Before changing
React web: the same rules; format with the project's `format` script and follow `fsdevops/references/react/` for state, routing and styling.
Plain JavaScript: `fsdevops/references/javascript.md`. Browser extension, including JavaScript to TypeScript: `fsdevops-build/references/extension.md`.

1. Read the files the brief names and their tests. Run the gate once to get a baseline (`fsdevops-qa`); record what already fails so you don't take the blame for it or hide it.
2. Check `.claude/ownership.md` (`fsdevops/references/ownership.md`). Builder-owned path: commit first, then follow the builder-safe rules. Generated path: change the source and regenerate.
3. Write the parity list (behaviour that must stay) into the brief if missing.
4. Research before building: apply the router's Official first rule.
5. Before writing a widget, follow `fsdevops-design/references/design-system.md`, "Reuse before building".

## Changing
- Apply the lean ladder (`fsdevops/references/lean-coding.md`): list touch points first, fix root causes once in shared code, note shortcuts.
- Smallest diff that meets the brief; match the surrounding code's style and libraries.
- A failing test first for bugs, then the fix.
- No drive-by refactors; list them as follow-ups. Never alter an approved, owner-tested feature or existing code the request does not name (owner rule 2026-12-01).
- After each batch of edits, format the Dart files you changed (required step, recipe `fsdevops-qa/references/format_dart.md`).
- Keep public APIs; when one must change, deprecate (`@Deprecated('Use X; removed in N')`) before removing.

## Upgrades (`references/upgrades.md`)
Flutter/Dart SDK, packages, Riverpod 2→3, go_router majors, Gradle/AGP, Windows runner changes.

## After
Docs in the same change (`fsdevops/references/coding-standards.md`): `[Unreleased]` line, touched feature files, index. Not done until complete, tested on a real target, and the feature file (including Tests) is updated. Gate, scenarios from the parity list (including the regression check in `fsdevops-qa`), reviewer. Report lines added versus removed.

Finish with a scratchpad: baseline, changes, parity results, follow-ups.
