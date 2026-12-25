---
availability:
  - { place: commands }
  - { place: screen }
domain: trash
references:
  - { kind: code, role: implementation, target: "src/effects.rs#restore" }
  - { kind: code, role: implementation, target: "src/main.rs#restore" }
  - { kind: code, role: implementation, target: "src/screen.rs#ask_restore" }
---

# Restore worktree

Puts a worktree from the trash back where it was, as it was: its folder with
its edits and ignored files, its branch, and an operation of git that was under
way. It overwrites nothing.
