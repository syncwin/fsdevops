# Domain map (one owner per domain)

| Domain | Owner |
|---|---|
| Stack and work-type routing | `fsdevops` |
| Write-less discipline, coding standards, i18n, accessibility rules | `fsdevops/references/*` |
| PRD, change brief, approval, project detection | `fsdevops-plan` |
| Desktop, mobile and web app builds and platform settings | `fsdevops-desktop-build`, `fsdevops-mobile-build`, `fsdevops-web-build` |
| Flutter and React structure, state, routing, theming | `references/flutter/`, `references/react/` |
| Safe changes to existing code, migrations, parity | `fsdevops-maintain` |
| Widgets, adaptive layout, design tokens in code, feed/list UI | `fsdevops-design` |
| API client, models, auth tokens, offline cache and outbox, sync | `fsdevops-api` |
| Secrets, secure storage, privacy, permissions, dependency licences | `fsdevops-security` |
| Frame budget, startup, memory, web bundle | `fsdevops-performance` |
| Mechanical gate, tests, scenarios, scope check | `fsdevops-qa` |
| Design and UX critique of finished UI (read-only) | `fsdevops-critic` |
| Independent review | `fsdevops-review` + agent `fsdevops-code-review` |
| SDK setup, CI, flavors, signing setup | `fsdevops-ci` |
| Versioning, changelog, packaging, store and site delivery | `fsdevops-release` |

A skill that needs another domain's rule loads that owner; it never restates the rule.
