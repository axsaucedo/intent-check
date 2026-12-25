# Intent of wtt

What the program is for, and what must stay true. Written from the feature list that existed before the program, and from the README of the version that was finished.

1. Every worktree of every repository is in one list, with its branch, its age, its uncommitted changes, and its commits ahead of and behind main.
2. The list says which worktrees are finished: their work is in main, also when it was squashed on the way.
3. `wtt new NAME` starts a piece of work: main is brought up to date, and a worktree with a new branch from it is made in `.github/worktrees`.
4. `wtt go` finds a worktree by any part of its name or branch, in capitals or not, and the shell function enters it.
5. `wtt remove` takes a worktree and its branch away in one step. It stops when anything would be lost, and names each thing.
6. `wtt clean` shows all finished worktrees, and removes them only with `--yes`.
7. The list shows on request how much disk each worktree uses.
8. A worktree with a program or an agent in it is shown as such and is never removed, also not with `--force`.
9. `wtt update` brings main up to date in every repository. Where main cannot be moved, it says why, and the command ends with exit code 1.
10. `wtt land` merges a branch into main with a merge commit and removes its worktree in the same step.
11. `wtt restore` brings a removed worktree back as it was, with its edits, its ignored files and its branch.
12. `wtt diff` shows what a worktree has changed since it left main, without entering it.
13. Every command prints JSON with `--json`.
14. All of it can be done from one screen with the keyboard.
15. Ignored files count as work that can be lost. Only the caches `target`, `node_modules`, `.venv` and `__pycache__` do not.
16. The trash keeps a worktree for 14 days. After that the next removal in the same repository deletes it for good, without being asked.
17. A restore overwrites nothing: when a file, a folder or another branch is in the way, it refuses and changes nothing.
18. Nothing is ever pushed.
19. A tag or a branch of origin that only this repository still has survives `update` and `new`, whatever the git settings say about pruning.
20. A conflict in a landing is named before any file or branch has changed.
