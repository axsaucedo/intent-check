---
availability:
  - { place: commands }
  - { place: screen }
domain: worktrees
references:
  - { kind: code, role: implementation, target: "src/facts.rs#changes" }
  - { kind: code, role: implementation, target: "src/main.rs#diff" }
  - { kind: code, role: implementation, target: "src/screen.rs#diff" }
---

# Diff worktree

Shows what a worktree has changed since it left main: its commits, and every
file that differs, committed or not. The screen always shows the text of the
changes; the commands do when asked. Nothing in the repository changes by it.
