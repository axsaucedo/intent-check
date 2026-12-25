---
appliesTo:
  - { type: capability, id: list-worktrees }
  - { type: capability, id: go-to-worktree }
  - { type: capability, id: clean-up-finished-worktrees }
  - { type: capability, id: browse-trash }
  - { type: capability, id: purge-trash }
  - { type: capability, id: update-main }
references:
  - { kind: code, role: implementation, target: "src/main.rs#read_repos" }
  - { kind: code, role: implementation, target: "src/git.rs#walk" }
---

# Every repository below the chosen folders is covered, and that of the current folder

The chosen folders are those that the `WTT_ROOT` environment variable names,
else `~/Programming`. Links and known cache folders are not followed, and
nothing below a repository is searched. Inside a submodule the repository
around it counts.
