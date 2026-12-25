---
availability:
  - { place: commands }
  - { place: screen }
domain: worktrees
references:
  - { kind: code, role: implementation, target: "src/mainline.rs#land" }
  - { kind: code, role: implementation, target: "src/screen.rs#ask_land" }
---

# Land worktree

Merges the branch of a worktree into main with the merge commit that git would
make, and then moves the worktree to the trash. Main takes in what origin has
at the same time. The owner's merge settings, and signing of commits when they
have turned it on, apply.
