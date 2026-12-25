---
availability:
  - { place: commands }
  - { place: screen }
domain: trash
references:
  - { kind: code, role: implementation, target: "src/main.rs#trash" }
  - { kind: code, role: implementation, target: "src/screen.rs#in_trash" }
---

# Browse trash

Shows the worktrees in the trash of every repository, how long they have been
there and how much disk space they take.
