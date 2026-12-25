---
name: fsdevops-review
description: Use when the user asks directly to review any Flutter, React, plain JavaScript or Chrome extension code. Independent review stage of Full-Stack DevOps. Reviews finished app code read-only through one lens per pass - security, quality, lean (over-engineering, judged by the lean ladder), debt (shortcut notes), accessibility or performance - reporting only findings with confidence 80 or higher in a fixed format with severity, location, evidence and fix, and ends with a one-line verdict. Run after the fsdevops-qa gate is green, preferably through the fsdevops-code-review agent.
---

# FSDevOps Review

Read-only. Scope: the folder and the approved brief; never the build transcript. When the caller gives a `git diff` or its file list, list the files to review from it and review related files together (a change with its callers and tests). Check each decided rule in the brief against the result; a broken one is Important. A security or review skill installed outside this plugin may be used as an extra check, never required. On a fix-loop re-run, only changed files.

## Lenses (one narrow lens per pass)
React web: read the Flutter terms below as their React forms: effects and hook rules, state ownership (`fsdevops/references/react/data.md`), XSS and bundle secrets (`fsdevops-security/references/web.md`), rerenders and bundle size.

| Lens | Look for |
|---|---|
| security | `fsdevops-security` rules: secrets in code or config, tokens in plain storage or logs, unvalidated deep links, risky permissions, unsafe dependencies |
| quality | docs out of step with the change (`coding-standards.md` Documentation standard: changelog line, feature file, index), bugs, unhandled errors and states, `BuildContext` across async gaps, state leaks, wrong provider scope, missing tests for changed behaviour, broken ownership rules; logic that already exists elsewhere (Important); when the work came with a brief or report, its evidence block (`fsdevops/references/factory-workflow.md`): a missing or empty line, a new item started while a known bug or half-built item could be worked on and no lane holds it (each Important) |
| lean | judged against the lean ladder (`fsdevops/references/lean-coding.md`): name the higher rung that covers it; code the plan didn't need, duplicate utilities, one-use abstractions, a second state or routing library, root causes patched per caller; a duplicate of an existing shared part (Important) |
| debt | every `shortcut: <limit>, upgrade when <condition>` note: missing limit or trigger, trigger already met, or a shortcut touching a never-cut area (validation, data loss, security, a11y) |
| a11y | missing semantics, small targets, contrast, keyboard paths on desktop |
| performance | rebuild storms, unbounded lists, heavy `build`, oversized images |

## Finding format
```
[Critical|Important|Minor] <title> (confidence NN)
Where: path:line
Evidence: <quoted code or behaviour>
Fix: <smallest change>
```
Only confidence >= 80. Security lens adds an "Unverified suspicions" list below 80.

## Verdict
One line: `PASS` (no Critical or Important), or `FAIL: N Critical, M Important`. A security-lens FAIL blocks release (`fsdevops-release`).

Agent-built change: apply the merge gate and a different human approver (`${CLAUDE_PLUGIN_ROOT}/skills/fsdevops/references/factory-workflow.md`).

Finish with a scratchpad: lens, scope, verdict.
