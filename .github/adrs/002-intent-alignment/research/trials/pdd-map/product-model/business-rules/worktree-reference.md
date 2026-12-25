---
appliesTo:
  - { type: capability, id: diff-worktree, contexts: [{ place: commands }] }
  - { type: capability, id: land-worktree, contexts: [{ place: commands }] }
  - { type: capability, id: remove-worktree, contexts: [{ place: commands }] }
  - { type: capability, id: restore-worktree, contexts: [{ place: commands }] }
references:
  - { kind: code, role: implementation, target: "src/main.rs#exact" }
  - { kind: code, role: implementation, target: "src/main.rs#ids" }
---

# A command names a worktree by its name, branch, REPO/NAME or path

The word must match exactly and mean one worktree. When several match, all are
named and nothing is done. A restore also takes the ID, alone or behind its
repository.
