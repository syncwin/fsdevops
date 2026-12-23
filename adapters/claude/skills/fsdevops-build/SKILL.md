---
name: fsdevops-build
description: "Use when the user asks directly for app or extension structure, routing, state, forms, styling, theming, permissions or testing questions: Flutter desktop or mobile, React + TypeScript or Flutter web, Chrome extensions, existing plain JavaScript web apps. Build stage of Full-Stack DevOps: creates new apps and adds modules or features, after an approved PRD. Not for Next.js, React Native, Node servers, Firefox or Safari extensions."
---

# FSDevOps Build

The approved PRD is the whole scope; write less by `fsdevops/references/lean-coding.md` and mark `shortcut:` notes. Research first (router's Official first rule; links in `fsdevops/references/official-docs.md`).

## Tech
A new project's tech is asked by `fsdevops-plan` (Questions). An existing project keeps its technology without a question. Next.js and server rendering: plan only. React Native and Node servers: not supported.

## Domain variants
Read the how-to file of each platform in scope, only those. No platform named: the detected project's, else desktop. Two platforms in one request: read each matching file and the shared tech doc once.

| Order | Trigger phrases | File | Platform and tech |
|---|---|---|---|
| 1 | chrome extension; browser extension; content script; popup extension | `references/extension.md` | Chrome, Manifest V3; TypeScript suggested for new, an existing one keeps its own; pages also use `references/web.md` |
| 2 | android; ios; iphone; mobile; phone | `references/mobile.md` | Flutter; Android first, then iOS |
| 3 | windows; macos; linux; desktop | `references/desktop.md` | Flutter; Windows first |
| 4 | web; website; web app; react; javascript app; tailwind; react router | `references/web.md` | React + TypeScript or Flutter; an existing plain JavaScript app: `fsdevops/references/javascript.md` |

## Steps (every platform)
1. Check the toolchain the how-to names. Missing: `fsdevops-ci`; ask before installing.
2. New app: scaffold as the how-to says. New feature or module: search for something to reuse first, keep the project's libraries, add no second one.
3. Format what you changed (Dart: `fsdevops-qa/references/format_dart.md`, required; web: the project's format script).
4. Run it on the first target.
5. Hand to `fsdevops-qa`. Before shipping, check the how-to's "Release-only differences".

Finish with a scratchpad: platform, tech, what changed, check results, device checks, open items.
