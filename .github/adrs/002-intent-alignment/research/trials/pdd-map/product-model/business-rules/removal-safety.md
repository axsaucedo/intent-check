---
appliesTo:
  - { type: entity, id: worktree, effect: changes, from: In its place, to: In the trash }
references:
  - { kind: code, role: implementation, target: "src/facts.rs#blockers" }
  - { kind: code, role: implementation, target: "src/effects.rs#against" }
---

# A worktree goes to the trash only when nothing in it would be lost or interrupted unnamed

Each thing in the way is named and stops the removal, unless it is forced and
the trash can keep it:

- changed, untracked, ignored or hidden files, and submodules that are set up
- commits that no other local branch, no tag and not origin's main holds
- an operation of git that is under way, such as a rebase, merge or bisect
- a running program with its folder or an open file there
- a lock that somebody else set
- another worktree inside, or a repository inside that has worktrees elsewhere
- being the main checkout, or having main checked out
- a folder that is missing, or on another disk than its repository
- any of these questions that got no answer

Ignored folders named `target`, `node_modules`, `.venv` or `__pycache__` are
caches that tools fill again, and are never in the way. The commits that a
landing brings into main are not in its way.
