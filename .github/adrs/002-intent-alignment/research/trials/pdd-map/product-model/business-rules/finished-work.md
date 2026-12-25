---
appliesTo:
  - { type: entity, id: worktree, facts: [State, Finished] }
references:
  - { kind: code, role: implementation, target: "src/facts.rs#state" }
---

# Finished means merged, or squashed into main

A branch is merged when main holds all its commits and it had some of its own,
and squashed when merging it would add nothing to main. A branch without a
commit of its own is new, not finished. Where the local and the origin main
have diverged, both must hold the work. What cannot be told is not finished.
