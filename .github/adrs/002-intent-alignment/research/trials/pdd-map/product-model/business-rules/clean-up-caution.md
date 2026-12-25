---
appliesTo:
  - { type: capability, id: clean-up-finished-worktrees, contexts: [{ place: commands }, { place: screen }] }
references:
  - { kind: code, role: implementation, target: "src/effects.rs#recent" }
---

# A clean-up takes only finished worktrees whose head was at rest for a day

A worktree whose head moved within the last day, or where that is not known,
stays, although a removal by name would take it.
