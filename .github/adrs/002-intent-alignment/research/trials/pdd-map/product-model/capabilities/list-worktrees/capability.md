---
availability:
  - { place: commands }
  - { place: screen }
domain: worktrees
references:
  - { kind: code, role: implementation, target: "src/main.rs#list" }
  - { kind: code, role: implementation, target: "src/screen.rs#read" }
  - { kind: code, role: implementation, target: "src/facts.rs#facts" }
---

# List worktrees

Shows every linked worktree of every repository, grouped by repository, with
its branch, how its work stands against main, and what is in the way of
removing it. Listing changes nothing in a repository and asks nothing of its
origin. Inside ph, its panes tell what a coding agent in a worktree does.
