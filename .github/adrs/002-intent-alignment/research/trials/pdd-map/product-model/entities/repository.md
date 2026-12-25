---
relations:
  - { entity: worktree, verb: has, cardinality: one-to-many }
references:
  - { kind: code, role: implementation, target: src/git.rs }
  - { kind: code, role: implementation, target: src/mainline.rs }
---

# Repository

A git repository on the developer's machine whose worktrees wtt shows.

## Information kept

- **Name** — the name of its folder
- **Path** — its main checkout, or its git folder when it is bare
- **Main branch** — the branch that origin names as its main, else main, else master, and the commit it stands at
- **Main against origin** — how bringing main up to date went: updated, current, ahead, no-remote, unreachable, diverged or blocked, with the reason
