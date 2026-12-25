# Change brief: <title>

- **Why:** the problem or request, with evidence (error, issue, screenshot).
- **Files to change:** exact paths. Anything else is scope creep.
- **Parity list:** behaviour that must stay the same.
- **Risks:** migrations, data loss, builder-owned or generated paths, platform differences.
- **Tests:** new or changed tests that prove the fix.
- **Threat model:** new input, data, permission, dependency or token this change adds, and its control ("none" if it adds none).
- **Rollback:** how to undo (revert commit, migration down step).
- **Domains touched:**
- **Done when:** gate green, scenarios pass, reviewer clean.
- **Block and build order:** the PRD block this belongs to (or "one block"); foundations first.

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
