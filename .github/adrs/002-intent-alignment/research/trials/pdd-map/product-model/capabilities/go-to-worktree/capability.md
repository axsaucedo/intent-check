---
availability:
  - { place: commands }
  - { place: screen }
domain: worktrees
references:
  - { kind: code, role: implementation, target: "src/main.rs#go" }
  - { kind: code, role: implementation, target: "src/screen.rs#enter" }
---

# Go to worktree

Takes the developer to a worktree's folder. With the function from the shell
set-up the developer's shell changes to that folder; without it the path is
printed.
