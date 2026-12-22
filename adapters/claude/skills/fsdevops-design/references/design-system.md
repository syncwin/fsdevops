# Design system rules (designer)

## Master file: `DESIGN.md` at the app repo root
One source for design decisions that every screen and the critic read. Create it on the first UI task (after `design-direction.md`); update it, never fork it. Sections: Direction (purpose, tone, signature), Colours (roles and reasons, both schemes), Type (families and roles, scale), Spacing, radii, elevation and motion tokens (name and value, pointing to the theme file), Components (what `packages/ui` offers), Avoid (lines from `anti-patterns.md` plus project ones), Decisions (dated). The theme code stays the source of values; `DESIGN.md` says why. No secrets or private data in it.

Flutter theming mechanics live in `fsdevops/references/flutter/theming.md`; accessibility in `fsdevops/references/accessibility.md`. This file adds the designer's decisions only.

## Reuse before building
Build UI by atomic design: tokens, atoms, molecules, organisms, templates, pages. A part uses only lower levels. Before a new part, search the inventory: reuse it, else add a variant, else build it at the lowest level that fits. When a second project needs a part, move it to the shared library instead of copying it.

| Step | Do | Evidence |
|---|---|---|
| 1 | Search the shared UI package (`packages/ui`), its catalog and existing screens for the job (not the look) | search terms and hits |
| 2 | Reuse as is | import path |
| 3 | Adapt: add a parameter or token, never fork a copy | diff in `packages/ui` |
| 4 | Build new only when 1-3 fail; name the gap | one line in the brief or scratchpad |
Keep a component inventory (the Widgetbook catalog, or `docs/components.md` without one), update it with each new part, and cite it in the brief.
Paths owned by a visual builder follow `fsdevops/references/ownership.md`.

## Tokens
- One source for colour roles, type scale, spacing, radii, elevation, motion durations. No literal colours, sizes or durations in screens.
- Spacing on a fixed step scale (for example 4, 8, 12, 16, 24, 32); repeated one-off values mean a missing token.
- Colour by role (surface, on-surface, primary, error), not by hue name. Prove contrast for both schemes on the actual pairs (text 4.5:1, large text and UI parts 3:1).
- Density follows the platform: tighter on desktop, 48 dp targets on touch.

## Components
- Small widget classes with plain values and callbacks; state is wired by the caller.
- Every interactive component covers: default, hover, focus, pressed, disabled, loading, error.
- Consistent patterns: same action, same label, same position across screens.

## States table (fill per screen)
| State | Shows | Action |
|---|---|---|
| Loading | skeleton or progress that keeps layout stable | none or cancel |
| Empty, first run | what this is and the first step | one primary action |
| Empty, filtered | which filter hid items | clear filters |
| Error | what failed in plain words | Retry |
| Offline | cached data marked as such | queue or retry later |
| Saved | quiet confirmation | undo when reversible |

## Adaptive layout decisions
Pick per screen: single column, list-detail, or multi-pane at each size class; navigation per `SKILL.md`; text width capped; input modes (touch, mouse, keyboard) all work; safe areas respected.

## Widgetbook
- One component per use-case group; a use-case per state and per size class; light and dark both viewable.
- Catalog use-cases double as screenshot sources for visual QA.

## Copy
Ease of use comes first. Labels are verbs in Title Case unless the product says otherwise; buttons carry icons; short helpful text sits where it is needed; error text says what happened and how to fix it; one term per concept; strings through `i18n.md`, with room for longer translations.
