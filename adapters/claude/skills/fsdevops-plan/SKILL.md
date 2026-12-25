---
name: fsdevops-plan
description: Use when the user asks directly for "plan this app", "write a PRD" or "what would this change touch". Planning stage of Full-Stack DevOps. Detects the project (stack, workspace, packages, targets, state and routing libraries, builder-owned paths), asks everything still open in question boxes, researches official docs, and writes a PRD for new apps and features or a change brief for updates, ending in the single approval gate before any code is written. Invoked by fsdevops first.
---

# FSDevOps Plan

## 1. Already built?
Before planning anything, search the code, merged PRs, branches and the queue and backlog files (compare them with the code; they can be stale). Report what exists, what is half-built and where you looked. Known bugs come first, then half-built items, then new work (`fsdevops/references/factory-workflow.md`, Building blocks and order of work).

## 2. Triage (once)
Read the project's `AGENTS.md`, PRD and architecture doc.
Follow the recipe `references/detect_project.md` on `<dir>` (Read, Glob, Grep). It reports the stack, workspace packages, Flutter/Dart constraints (or the React web facts), targets present (`windows/`, `android/`, `ios/`, `web/`, `macos/`, `linux/`), state, routing, model and database libraries, codegen use, lints, tests count, an ownership file, and a `.nowa/` folder (visual builder in use).

## 3. Questions
For a new app, ask the essential questions until you know exactly what the user wants to build; only then write the PRD. List what is already decided, each with its source. Ask everything still open that the user alone knows, in question boxes, with your default filled in; never assume. Usually up to five; a large feature may need more, in rounds. Typical:
- Tech, new project only: ask here, before any code. New web: React + TypeScript (suggested) or Flutter. Desktop and mobile: Flutter. New extension: TypeScript suggested. An existing project keeps its technology without a question; ask only when the user wants a switch or a review finds a serious problem. Never switch silently.
- App name and a short code prefix for packages (propose candidates from the name).
- Targets and order (default: Windows desktop first, then Android, iOS, web).
- Backend: existing API/OpenAPI spec, or none yet (mock repositories).
- Is a visual builder editing part of the UI? Which package?
- Anything they must use or must avoid (packages, licences).
- UI work: mockup options first? (section 6, Mockups).
- New React app: styling, once per app: Tailwind (default), Material UI, or custom CSS. One, never mixed (`fsdevops/references/web-react-stack.md`).

## 4. Research
Apply the router's Official first rule and cite the source for each choice. Link the official pages the plan depends on (`fsdevops/references/official-docs.md`); re-fetch any page whose rule decides the design. Mark anything not verified.

## 5. Write the brief
- Before planning, read the touched code and list every touch point (callers, tests, fixtures, config, exports, docs, generated files) per the lean ladder (`fsdevops/references/lean-coding.md`); the brief's file list is that list. Plan the first ladder rung that works and name what you skipped.
- New app or feature: `references/prd-template.md`.
- Update, DevOps, release: `references/change-brief-template.md`.
- New app: split it into building blocks in build order (Foundation, most crucial, next most crucial, less crucial) in the PRD's table: what each holds, depends on, and lets the user do when finished. A feature or fix names its block; a small job is one block.
- Each item must fit build, tests, review, docs and joining in the agreed time; else cut it to a smaller part that is complete by itself. Say where each part can be finished (cloud, PC, phone).
- Fill the evidence rows and put foundations first in the build order.
- Name the domains it touches so the router loads only those role skills.
- Each brief names the stage skills that will run and the lean ladder.
- New app with a builder: include `.claude/ownership.md` in the file list.

## 6. Approval gate
A new-app PRD without its building blocks table is not ready for approval (a small job needs none). Show the brief, ask for one yes. The yes covers building and checking in the working folder only; publishing, pushing or signing with real keys needs its own yes.

**Mockups (UI work).** Before any new screen, page, flow or component, or any change that alters look or layout, ask in the section 3 question box whether the user wants mockup options first. After a yes, make 2 to 3 options in Claude's design tool or as images and show them with the brief, saying which one you recommend and why: this same approval picks one or a mix, and only that is built. Skip only for a bug fix or text correction that restores an approved look. No UI code before the answer and, after a yes, the choice. Record it in the `Mockups` evidence line.

Agent-built change: write the issue with acceptance criteria and name the tests first (`${CLAUDE_PLUGIN_ROOT}/skills/fsdevops/references/factory-workflow.md`).

Finish with a scratchpad: detected facts, answers, decisions, open items.
