# Components and design tokens

Design rules (reuse ladder, tokens, states, copy) are in `fsdevops-design/references/design-system.md` and apply here; read `packages/ui` as `src/components/` and its Widgetbook catalog as `docs/components.md`.

## Atomic design: the one structure for parts
tokens -> atoms -> molecules -> organisms -> templates -> pages

| Level | Is | Home |
|---|---|---|
| Atom | button, input, icon | `src/components/atoms/` |
| Molecule | field with label and error | `src/components/molecules/` |
| Organism | form, header, data list | `src/components/organisms/` |
| Template | page layout without data | `src/components/templates/` |
| Page | a template plus real data | `src/features/<feature>/` |

- A part uses only parts of a lower level.
- Atoms and molecules hold no data fetching or app state; components take data and callbacks.
- Every value comes from tokens.
- Before a new part: search the inventory, then reuse, then extend with a variant, and only then build new, at the lowest level that fits. Never copy.
- The inventory, `docs/components.md`, lists each part with its level, variants and `file:line`.
- One-off markup is not forced into a level (the lean ladder still applies: no part without a use).
- A second product needing the same parts: move them to one shared package (`fsdevops/references/web-react-stack.md`, "Monorepo").

Native elements first (`button`, `a`, `label`, `dialog`); a `div` with a click handler is a defect. Icon-only controls have an accessible name. Every input has a visible label.

## One token file
`src/styles/tokens.css` holds colour roles, type scale, spacing, radii, shadows, motion, with light and dark (`prefers-color-scheme`). No literal colour or size in components.

| Styling (one per app) | Tokens | Components |
|---|---|---|
| Tailwind (default) | declared in `@theme`, which creates the utilities (plain `:root` variables do not) | utility classes in markup; repeats become a component, not a class |
| Material UI | theme with `cssVariables: true`, tied to the token file | MUI components; styles through `theme.vars` and `applyStyles` |
| Custom CSS | `:root` variables | `*.module.css` beside the component; only the token file and a small base file are global |

Never mix two: no Tailwind classes in a Material UI app, no `sx` in a Tailwind app.

Unverified: that Material UI builds unchanged under Bun, and how far its theme can read CSS variables (it derives shades from palette values). Prove it with a build and both colour schemes before the first feature; if it fails, stop and tell the user.

Component libraries that copy source into the project (for example shadcn) need the user's yes and follow the same inventory; no official Bun template is known.

## Layout and accessibility
- Fluid layouts; breakpoints from the token scale. Check 360 px wide, and text zoom to 200%.
- Visible focus on every control; never remove the outline without a replacement.
- After a route change, set the document title and move focus to the main heading.
- Dialogs trap and restore focus; `Esc` closes.
- Honour `prefers-reduced-motion`.
- Announce async results in a live region.
