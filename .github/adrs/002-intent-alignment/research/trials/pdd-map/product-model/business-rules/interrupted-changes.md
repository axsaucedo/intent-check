---
appliesTo:
  - { type: capability, id: remove-worktree }
  - { type: capability, id: restore-worktree }
  - { type: capability, id: land-worktree }
references:
  - { kind: code, role: implementation, target: src/effects.rs }
  - { kind: code, role: implementation, target: "src/mainline.rs#landed" }
---

# A removal, restore or landing that was cut off can be run again

Wherever it stopped, the worktree is in its place or can be restored, and the
second run ends what the first began. A landing makes no second merge.
