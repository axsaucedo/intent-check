---
entities:
  - entity: worktree
    shows: [Path, Branch]
    collects: [Name]
  - entity: repository
    shows: [Path]
references:
  - { kind: code, role: implementation, target: "src/screen.rs#ask_new" }
---

# New worktree

Where the name of a new worktree is given, and where it is said which
repository, branch and folder it gets before it is made.
