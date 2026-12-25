---
availability:
  - { place: commands }
  - { place: screen }
domain: worktrees
references:
  - { kind: code, role: implementation, target: "src/effects.rs#remove" }
  - { kind: code, role: implementation, target: "src/main.rs#remove" }
  - { kind: code, role: implementation, target: "src/screen.rs#ask_remove" }
---

# Remove worktree

Moves a worktree to the trash as it is, with its edits and ignored files, and
its branch with it. The commands can force what the trash is able to keep; the
screen cannot.
