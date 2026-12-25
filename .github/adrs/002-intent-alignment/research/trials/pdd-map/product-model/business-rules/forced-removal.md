---
appliesTo:
  - { type: capability, id: remove-worktree, contexts: [{ place: commands }] }
references:
  - { kind: code, role: implementation, target: "src/facts.rs#forceable" }
---

# Force passes only what the trash can keep

Files, submodules, commits and an operation of git under way go to the trash
with the worktree when the removal is forced, and are named. Everything else
that is in the way stops a forced removal like any other.
