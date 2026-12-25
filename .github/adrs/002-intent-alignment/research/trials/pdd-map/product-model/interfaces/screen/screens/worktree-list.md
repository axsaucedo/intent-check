---
entities:
  - entity: worktree
    shows: [Name, Path, Branch, State, Finished, Last commit, Ahead and behind, Programs inside, In the way, Size]
  - entity: repository
    shows: [Name, Path, Main against origin]
references:
  - { kind: code, role: implementation, target: src/screen.rs }
---

# Worktree list

Every linked worktree under its repository. One is selected; the list says what
is in the way of removing it, and what is being done right now. Questions
before a change, and what came of it, appear here.
