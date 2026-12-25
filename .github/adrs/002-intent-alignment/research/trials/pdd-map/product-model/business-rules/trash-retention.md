---
appliesTo:
  - { type: entity, id: worktree, effect: removes }
references:
  - { kind: code, role: implementation, target: "src/main.rs#purge_old" }
  - { kind: code, role: implementation, target: "src/effects.rs#purge" }
---

# The trash keeps a worktree for 14 days

After that the next removal, landing or clean-up in the same repository deletes
it for good, or a purge does. wtt deletes nothing before then, except in a purge
with a smaller number of days. No timer runs: until one of these happens the
worktree stays and takes its disk space.
