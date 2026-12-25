---
type: cli
actors: [developer]
entryPoints:
  - cli: wtt
references:
  - { kind: code, role: implementation, target: src/screen.rs }
---

# Screen

The full-terminal view that `wtt` alone opens: every worktree in one list, with
a key for each thing to do. It needs a terminal to read keys from.
