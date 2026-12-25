---
availability:
  - { place: commands }
  - { place: screen }
domain: worktrees
references:
  - { kind: code, role: implementation, target: "src/main.rs#clean" }
  - { kind: code, role: implementation, target: "src/screen.rs#finished" }
---

# Clean up finished worktrees

Moves all finished worktrees of every repository to the trash at once, apart
from those that something is in the way of. Asked without a yes, it only shows
what would go.
