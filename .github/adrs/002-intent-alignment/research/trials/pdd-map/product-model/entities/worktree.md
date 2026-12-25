---
references:
  - { kind: code, role: implementation, target: src/facts.rs }
  - { kind: code, role: implementation, target: src/git.rs }
  - { kind: code, role: implementation, target: src/effects.rs }
---

# Worktree

A folder in which one branch or commit of a repository is checked out. What
wtt knows about it is read from git and the machine each time; what cannot be
found out is shown as not known.

## Information kept

- **Name** — its path below `.github/worktrees` in its repository, else the name of its folder
- **Path** — where its folder is, or was before it went to the trash
- **Main checkout** — whether it is the repository's own checkout rather than a linked worktree
- **Branch** — the branch it is on, or the one that a rebase or bisect under way began on; none when it is detached
- **Head** — the commit it stands at
- **State** — how its work stands against main: main, new, open, merged, squashed, detached or unknown
- **Finished** — whether its work is merged, or squashed into main
- **Last commit** — when its commit was made
- **Ahead and behind** — how many commits it has that main lacks, and the reverse
- **Uncommitted files** — how many files are changed, untracked, and ignored apart from known caches
- **Programs inside** — each running program with its folder or an open file there, with its process number and, for a coding agent in a ph pane, what the agent does
- **In the way** — each reason not to remove it, with the names of what would be lost or interrupted
- **Size** — the disk space that it takes
- **Commits since main** — the commits made since it left main
- **Changed files** — the files that differ from where it left main, uncommitted and untracked ones included, with the lines added and deleted
- **Patch** — the text of those changes
- **ID** — what names it in the trash
- **Removed at** — when it went to the trash

## States

### In its place

Its folder is where the developer works in it, and git knows it there.

### In the trash

Its folder, with its edits and ignored files, lies in the trash of its
repository together with its branch. It is no longer listed among the
worktrees, still takes its disk space, and can be restored.
