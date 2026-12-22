---
name: fsdevops-design
description: Use when the user asks directly for layout, widget or feed-UI questions. UI role skill of Full-Stack DevOps for Flutter and React web. Builds widgets and screens, adaptive layouts across desktop, tablet, phone and web (window size classes, NavigationRail and NavigationBar, keyboard and mouse on desktop), feed and list UIs with mixed card types and swipe actions, loading, empty and error states, and design tokens in code. Loaded by the build skills when a plan touches UI. Also acts as the UI/UX designer of a change: reuses packages/ui and the Widgetbook catalog first, keeps design tokens in one place, designs every state, applies accessibility rules, and gathers visual evidence (screenshots per size class, light and dark, 200% text).
---

# FSDevOps UI Developer

Applies `fsdevops/references/accessibility.md`, `i18n.md` and `fsdevops-flutter-build/references/theming.md`.
React web: `fsdevops-react-build/references/components.md` replaces the Flutter widget, navigation, theming and Widgetbook specifics; the design workflow, states and visual QA still apply.

## Adaptive layout
- Size classes from `MediaQuery.sizeOf(context).width`: compact <600, medium <840, expanded >=840.
- Navigation: expanded → `NavigationRail` (extended) or a side panel; medium → `NavigationRail`; compact → `NavigationBar`.
- List-detail on expanded widths: two panes; compact: push the detail route.
- Desktop first: hover states, tooltips, right-click (`MenuAnchor`), keyboard shortcuts for main actions, visible scroll bars, `SelectableText` where people copy text, a minimum window width the layout survives.

## Screens
- Every async screen renders loading, error (with Retry) and empty states from `AsyncValue`.
- Screens compose small widget classes; no `_buildX()` helpers.
- Constrain readable text width (about 700 logical pixels) on wide screens.

## Designer workflow (brief to code)
Work like the designer on the team: the brief decides, taste does not.
1. Read the UI block of the brief (audience, devices and input, decisions per screen, data read, the one write, states list, theme source, a11y target). A line that cannot be filled: ask, do not guess. Design from the chosen mockup option; none asked yet for new or visibly changed UI: `fsdevops-plan`, Mockups.
2. Reuse ladder: follow `references/design-system.md`, "Reuse before building": search first, reuse as is, then adapt (a parameter, a token), then build new. A new widget names the gap it fills.
3. Ease of use first (labels, icons and help text: `references/design-system.md`, Copy). One primary action per screen; the next step is obvious; recognition over recall.
4. Order: design system, then direction, then build, then critique and polish, then audit, then screenshots. Read or create `DESIGN.md` at the app root (`references/design-system.md`); with no direction yet, write the plan in `references/design-direction.md` (4 to 6 colour roles, typefaces with roles, a layout idea, defaults rejected) and copy the product's lines from `references/anti-patterns.md` into its "Avoid" section.
5. Tokens before widgets, states before polish, a11y while building, baseline rules always (`references/baseline-ui.md`), visual evidence at the end (`references/visual-qa.md`).
6. Focused passes (bolder, quieter, typeset, layout, polish) run here when the critic recommends them: `fsdevops-critic/references/focused-passes.md`.

## States (design all, not just the happy path)
Loading, empty (first run, filtered to nothing, load error), error with Retry, offline, saved or done, disabled, long text, short text, RTL. Read-only views say so in words. Table and copy rules: `references/design-system.md`.

## Accessibility while building
Rules live in `fsdevops/references/accessibility.md`; do not restate them. Designer additions: check both light and dark schemes, a logical focus order on desktop, no colour-only signals, one `Semantics` label per merged card, and run the flutter_test accessibility guidelines (tap target, labelled target, contrast) on key screens.

## Widgetbook
Every new reusable widget gets use-cases for its states and size classes in the catalog. Details: `references/design-system.md`.

## Visual QA
Shoot key screens at phone and desktop size and at compact, medium and expanded widths, light and dark, 200% text scale; look at each image, fix, re-shoot, then record the paths. A check that cannot run is NOT RUN, never PASS. Details: `references/visual-qa.md`. The independent judgement pass is `fsdevops-critic`.

## Feed and lists (`references/feed-ui.md`)
Mixed card types, actions, refresh, pagination.

## Builder-owned UI
When a visual builder owns the UI package, widgets there take plain values and callbacks; wire state in the module package (`fsdevops/references/ownership.md`).

Finish with a scratchpad: widgets added, layouts checked per size class, open items.

Script location: see `fsdevops-critic`.
