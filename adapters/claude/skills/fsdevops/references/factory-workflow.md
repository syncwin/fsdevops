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
| Half-built items | the bug or half-built item this finishes, or "none left" and where you looked; the block it belongs to |
| Already built? | code, merged PRs and branches searched, and what was found |
| Related feedback | earlier requests merged into this one, or "none" |
| Decided and open | decisions with their source; open questions asked and answered (never assumed) |
| Reused parts | `file:line` of each shared part reused, or the new shared part and its home |
| Foundations | what this depends on, each one built, tested and reviewed, or "none"; until then the dependent work does not start |
| Docs | AGENTS.md, PRD and architecture doc read; result checked against them; what was updated |
| Mockups | UI work: asked, the answer, the chosen option (link or file); else `no UI change` or `fix restores approved look` |
| QA | each check PASS, FAIL or NOT RUN |
| Independent review | who reviewed (not the builder), lenses run including lean, verdict |

1. The brief carries the first eight lines, the report all ten. "None" is a valid answer only with where you looked.
2. A brief or report with a missing or empty line is sent back once, then reported to the user. It is never accepted as done.
3. The reviewer raises an Important finding (blocks the merge) for: a missing line, a duplicate of an existing shared part, logic that already exists elsewhere, or a new item started while a known bug or half-built item could be worked on and no lane holds it.
4. A self-review or a review done from memory never counts as the independent review. If no separate reviewer is available, write NOT RUN and ask the user before merging.
5. A decision made during the work is added to the PRD (its Updates log); the PRD is never replaced or rewritten unless the user asks.
6. A mistake of the same kind seen a second time becomes a check (a line here, a review lens or a validator rule), not another note.

## Building blocks and order of work

1. **Blocks.** Every new app is split into building blocks in build order: Foundation (what other blocks depend on), Most crucial (what makes it usable at all), Next most crucial (one block or more), Less crucial (nothing waits on it). Each block names what it holds, the blocks it depends on and what the user can do when it is finished. A small job (one screen, a script, a single fix) is one block, with no block table.
2. **Three groups in each block:** bugfixes, small items, major items.
3. **Order, always:** (1) known bugs in anything already built, whatever its block, half-built fixes first; (2) other half-built items; (3) new items of the current block. A new item starts only when every bug and half-built item is done, or waits on the user or on something out of reach (name it), or another agreed lane is already working on it. Among half-built items, take first what the most other work waits on.
4. **Half-built** means started, but build, tests, review, docs or joining is missing. Label it `[half-built: <exactly what is left>; waits on <who or what>]`. When only a user check, a merge yes or a release is left, it counts as built.
5. **Before starting an item,** check that build, tests, review, docs and joining fit in the time left. If not, cut it to a smaller part that is complete by itself, or do not start it.
6. **Next block:** starts when the current one is built, tested and reviewed; the user's own checks and the release may follow.

## Parallel work

- Default split, all from the current block: Agent 1 bugs (from any block), Agent 2 small items, Agent 3 one major item; in each, half-built items come before new ones. When time or tokens are short, only the bug agent runs. An empty lane helps finish the same block or stays empty; nothing from a later block starts early. Own branch and worktree each, cut from the latest `origin/main`, no shared files, at most three at once, merged and checked together.
- A new worktree may copy warm build caches from the main checkout; caches only, never secrets or `.env` files.
- Before starting them, ask the user once in a question box: agents in this chat (default) or separate sessions.
- When a version only waits for the user's test or release, the next version starts on its own branch; the waiting version takes only its own fixes.
