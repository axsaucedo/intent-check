---
appliesTo:
  - { type: capability, id: land-worktree }
  - { type: capability, id: update-main }
  - { type: capability, id: create-worktree }
references:
  - { kind: code, role: implementation, target: src/mainline.rs }
  - { kind: doc, role: intent, target: README.md }
---

# Nothing is ever pushed

Origin is only read. Pushing what has landed is left to the developer.
