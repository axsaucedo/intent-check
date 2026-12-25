---
id: wtt
summary: Every git worktree of every repository in one place, to create, enter, land and clear away without losing work.
category: developer-tools
tags: [git, worktrees, terminal]
languages: [en]
limitations:
  - Nothing is ever pushed.
  - It runs on a Mac with the git and lsof that are there; Linux is not tried.
  - A worktree of a repository that keeps its refs in the reftable format is never moved to the trash.
  - A worktree on another disk than its repository's git folder is never moved to the trash.
references:
  - { kind: doc, role: intent, target: README.md }
  - { kind: code, role: implementation, target: src/main.rs }
---

# wtt

wtt shows every git worktree of every repository in one place, creates and
enters them, lands them, and clears away the finished ones.

## Intent

Nothing that exists only in a worktree goes away without being named, and what
goes away can be brought back for 14 days.
