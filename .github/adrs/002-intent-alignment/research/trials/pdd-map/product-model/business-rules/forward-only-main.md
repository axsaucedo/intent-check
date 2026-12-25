---
appliesTo:
  - { type: entity, id: repository, effect: changes, facts: [Main branch] }
references:
  - { kind: code, role: implementation, target: "src/mainline.rs#move_main" }
---

# Main only moves forward, together with its checkout

Main never loses a commit. Where it cannot move forward, or a file would be
overwritten, neither main nor any file changes.
