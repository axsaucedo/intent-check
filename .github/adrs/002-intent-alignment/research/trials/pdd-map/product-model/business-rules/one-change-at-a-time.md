---
appliesTo:
  - { type: capability, id: remove-worktree }
  - { type: capability, id: restore-worktree }
  - { type: capability, id: purge-trash }
  - { type: capability, id: clean-up-finished-worktrees }
  - { type: capability, id: land-worktree }
references:
  - { kind: code, role: implementation, target: "src/effects.rs#alone" }
  - { kind: code, role: implementation, target: "src/screen.rs#idle" }
---

# Two changes to the trash of one repository never run together

The second one waits about 30 seconds for the first, and then gives up and says
so. The screen starts only one change at a time.
