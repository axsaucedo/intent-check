---
availability:
  - { place: commands }
  - { place: screen }
domain: worktrees
references:
  - { kind: code, role: implementation, target: "src/mainline.rs#new" }
  - { kind: code, role: implementation, target: "src/screen.rs#ask_new" }
---

# Create worktree

Makes a worktree and a branch of the same name that starts from an up to date
main. Its folder is below `.github/worktrees` in the repository, and that
folder is kept out of the status of the main checkout.
