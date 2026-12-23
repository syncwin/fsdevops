# Factory workflow

Use when an agent builds the change and automated gates decide. Keep issues small and well described. Never run it without review.

1. **Issue first.** Every change starts as a written issue: the problem plus acceptance criteria (how we know it is fixed). No issue, no work.
2. **Tests first.** Each criterion gets a test before the code. A criterion with no test is not covered by the merge gate.
3. **Own worktree and branch.** The building agent works in its own worktree and branch, then opens a PR that links the issue.
4. **CI loop.** CI runs the tests. On failure the result goes back to the agent to fix. Set a limit (for example 3 tries); after that, stop and report what failed.
5. **Merge gate.** All three must be true: tests passed, review approved, scope matches the issue. Only then merge.
6. **Human review on every PR.** Whoever requested the change is not the one who approves it.
7. **Holdout scenarios (larger work, optional).** Acceptance tests the building agent never sees, run by the reviewer after the build.
8. **Do not** use a no-review setup, widen scope mid-PR, or let the building agent edit the tests to make them pass.

## Evidence block (required)

Applies to every change, with or without the loop above.

| Line | Evidence to write |
|---|---|
| Half-built items | the half-built item this finishes, or "none left" and where you looked |
| Already built? | code, merged PRs and branches searched, and what was found |
| Related feedback | earlier requests merged into this one, or "none" |
| Decided and open | decisions with their source; open questions asked and answered (never assumed) |
| Reused parts | `file:line` of each shared part reused, or the new shared part and its home |
| Foundations | what this depends on, each one finished, tested and released, or "none"; until then the dependent work does not start |
| Docs | AGENTS.md, PRD and architecture doc read; result checked against them; what was updated |
| Mockups | UI work: asked, the answer, the chosen option (link or file); else `no UI change` or `fix restores approved look` |
| QA | each check PASS, FAIL or NOT RUN |
| Independent review | who reviewed (not the builder), lenses run including lean, verdict |

1. The brief carries the first eight lines, the report all ten. "None" is a valid answer only with where you looked.
2. A brief or report with a missing or empty line is sent back once, then reported to the user. It is never accepted as done.
3. The reviewer raises an Important finding (blocks the merge) for: a missing line, a duplicate of an existing shared part, logic that already exists elsewhere, or new work started while a half-built item waits.
4. A self-review or a review done from memory never counts as the independent review. If no separate reviewer is available, write NOT RUN and ask the user before merging.
5. A decision made during the work is added to the PRD (its Updates log); the PRD is never replaced or rewritten unless the user asks.
6. A mistake of the same kind seen a second time becomes a check (a line here, a review lens or a validator rule), not another note.

## Parallel work

- Default split: Agent 1 bugs, Agent 2 small, half-built and pending items, Agent 3 one major item. Own branch and worktree each, cut from the latest `origin/main`, no shared files, at most three at once, merged and checked together.
- A new worktree may copy warm build caches from the main checkout; caches only, never secrets or `.env` files.
- Before starting them, ask the user once in a question box: agents in this chat (default) or separate sessions.
- When a version only waits for the user's test or release, the next version starts on its own branch; the waiting version takes only its own fixes.
