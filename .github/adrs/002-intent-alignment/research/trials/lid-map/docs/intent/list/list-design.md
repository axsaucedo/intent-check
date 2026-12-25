---
parent: high-level-design
prefix: LIST
---

# List

## Context and Design Philosophy

This is the part that shows every git worktree of every repository in one place, and takes a person to one of them. It covers finding repositories, reading their worktrees, naming a worktree in a command, `wtt list`, `wtt go` and `wtt shell`.

Looking must be safe at any moment, also while agents work in the worktrees, so nothing here writes to a repository (`src/git.rs:1`).

## Finding repositories

The roots are the folders in `WTT_ROOT`, separated by colons, or `~/Programming` (`src/main.rs:202-204`). `walk` goes down from them, stops at a folder that holds a `.git` folder, follows no links, and skips four known caches: `target`, `node_modules`, `.venv`, `__pycache__` (`src/git.rs:14, 344-361`).

The repository of the current folder is added, wherever it lies. Inside a submodule that is the repository around it (`discover`, `src/git.rs:364`). `--repo PATH` replaces all of this by one repository.

Without `--all`, repositories without linked worktrees are dropped before git is asked, by a look into `worktrees` in the git folder (`has_linked`, `src/git.rs:404`).

A repository that git cannot read is named on stderr and left out; the others are still shown and the exit code stays 0 (`src/main.rs:190-217`). When only the main checkout is broken, git is asked from a linked worktree (`src/git.rs:411-417`).

## Reading worktrees

`git worktree list --porcelain -z` names the worktrees (`open`, `src/git.rs:409`). For each one `tree()` adds what git does not say:

- **Its own git folder** (`admin`). None when the folder is gone, plain, a clone, or a copy of another worktree (`src/git.rs:383-389`).
- **Its real path**, as the file system writes it. An accent can be written in two ways (`src/git.rs:454`).
- **Its branch during a rebase or bisect**, which git itself does not show (`operation_branch`, `src/git.rs:392`).

The name is the path below `.github/worktrees`, else the last folder of the path. A main checkout has the name of its repository (`src/git.rs:73-77, 460`).

A bare repository's own entry is left out (`src/git.rs:439`). Sorted order is the main checkout first, then by name (`src/git.rs:428`).

## Reading writes nothing

`git::command` prepares every git that only reads (`src/git.rs:224-242`):

- It drops the caller's `GIT_*` variables, but for five that name settings, so `GIT_DIR` and the like cannot point it elsewhere.
- It turns off optional locks, the fsmonitor daemon, lfs filters, lazy fetches and password prompts.
- `git::git` adds a ceiling at the parent folder. Without it a plain folder that took the place of a worktree would get the answers of the main checkout (`src/git.rs:244-255`).

What git has to write to answer a question goes into a temporary folder that disappears with the value (`Temp`, `src/git.rs:277-300`).

## Naming a worktree

There are two ways to say which worktree is meant.

| | Exact (`diff`, `remove`, `land`, and `restore` as a second try) | Part (`go`, the screen's filter) |
|---|---|---|
| Takes | name, branch, REPO/NAME, or a path in any form | an exact name, branch or REPO/NAME; else a part of REPO/NAME or branch, in any case |
| Takes a path | yes, also through links | never, so the current folder cannot change the answer |
| Main checkouts | included | only when no linked worktree holds the part |

One match is used. None or several is a failure that lists the paths in `matches` (`src/main.rs:396-456`). A worktree whose folder is gone cannot be entered or compared (`only`, `src/main.rs:411`).

A copy of a repository still lists the original's worktrees. When a path matches twice, the one that is really registered there wins (`src/main.rs:401-403`).

## The list

`wtt list --json` gives `{"worktrees": [...]}`, each with exactly these fields (`Facts`, `src/facts.rs:16-34`): `repo name path branch head main_checkout state finished committed ahead behind changed untracked ignored busy blockers size`. What could not be found out is null.

As text there is one line per worktree under its repository: name, branch, state, age of the last commit, commits ahead and behind, size if asked for, and what is in the way. What runs there comes first, since the end is cut first (`notes`, `src/main.rs:332-361`).

- **Age** is in the largest unit that fits: `now`, `m`, `h`, `d` up to 14 days, `w` up to 63 days, `mo`, `y` (`src/main.rs:364-379`).
- **Size** comes from `du -s -k` and only with `--size`; it is null when du fails (`src/facts.rs:105-119`). The total does not count worktrees twice that lie in a shown main checkout (`src/main.rs:260-265`).

Work runs in parallel, `WTT_JOBS` at a time or one per processor (`src/git.rs:324-341`).

## Going there

`wtt go PART` prints one path. `wtt shell` prints a zsh function named `wtt` that runs `wtt go`, or the screen when called without arguments, and changes the folder if the output is one (`SHELL`, `src/main.rs:458-472`). Everything else passes through with its exit code.

## Decisions & Alternatives

| Decision | Chosen | Alternatives Considered | Rationale |
|----------|--------|------------------------|-----------|
| Entering a worktree | A shell function that calls `wtt go` | A program that changes the folder | A program cannot change the folder of the shell that started it (`src/main.rs:458`) |
| When lsof is asked | Before the first git | Beside it | A git that ends while lsof looks can lose its parent, and then looks like a program in the worktree (`src/main.rs:237-238`) |
| Which git runs | On a Mac, `/usr/bin/git` is resolved once through `xcrun` | Always `git` | The system's git only starts another one, which takes longer than most answers (`src/git.rs:211-222`) |
| Commits of a repository | One `for-each-ref` for all branch tips | One question per worktree | One question answers for all; check `git_calls` limits the count because starting git is most of the time of a list (`check/facts.py:939-940`) |
| Known caches | Four fixed names | A setting | Folders that tools fill and can fill again (`src/git.rs:13`); why just these four is said to be in ADR-001 |
| `go` takes no path | Only names and parts | Paths too | The folder it runs in never changes the answer (`check/facts.py:1036`) |
| Default root | `~/Programming` | The home folder, a settings file | [inferred] The author's own layout |

## Open Questions & Future Decisions

### Deferred
1. Only zsh is supported by `wtt shell`. Is that meant to stay so? Nothing says it.
2. The walk has no limit in depth, and a missing root in `WTT_ROOT` is passed over in silence (check `walk` expects that).
3. Two root folders that hold the same repository are merged, but a copied repository shows the original's worktrees as missing. Is that wanted in the list?
4. With git older than 2.41 the shared question fails and each commit is asked for by itself (`src/git.rs:108`). The oldest git that works is written nowhere.
5. The README says Linux is not tried. The code has a Linux branch in the trash only (`src/effects.rs:543`).

## Relies on

- [inferred] The list shows each worktree's state, counts and reasons as judged there (`state` § What finished means, § What is in the way; STATE-FIN-001, STATE-WAY-001). Unpinned: checks of the list look at the text, not at agreement with the owner.
- [inferred] A worktree that lies in the trash with wtt's note is kept out of the list (`trash` § The note, TRASH-NOTE-001). Pinned by `trash_hidden` in `check/facts.py`.
- [inferred] List and errors are drawn with the shared inks and frame (`command-line` § The look, CLI-LOOK-001). Pinned by `list_text` in `check/facts.py`.

## References

- `src/git.rs`, `src/main.rs:190-482`, `src/facts.rs:14-119`
- Checks: `check/facts.py`
- External: `git`, `lsof`, `du`, `xcrun`, zsh
