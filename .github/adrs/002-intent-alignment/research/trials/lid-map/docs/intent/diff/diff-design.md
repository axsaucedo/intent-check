---
parent: high-level-design
prefix: DIFF
---

# Diff

## Context and Design Philosophy

This is the part that shows what a worktree has changed since it left main, without entering it: its commits, its files, and the text of the changes if asked for.

It answers "what is in there?" before someone lands or removes a worktree, so it includes work that is not committed and files that git does not track yet. The code is `changes` in `src/facts.rs:542-661` and `diff` in `src/main.rs:495-529`.

## Where a branch left main

The base is the merge base of HEAD and the tips of main. With two mains it is the later of the two places where the branch left them (`src/facts.rs:577-581`). What came into the branch by merging main is therefore not shown as its own.

There is no answer when main is unknown, the branch has no commit, or it shares no history with main. Each says so in words (`src/facts.rs:577-581`).

## What is compared

The base is compared with the files on disk, so staged, unstaged and committed changes come as one.

| Part | From |
|---|---|
| Commits | `git log base..HEAD` |
| Tracked files | `git diff` from the base to the folder, with renames found |
| Untracked files | added to a temporary index of their own, then compared; status `?` |
| A repository inside | named with status `?` and without numbers |

Ignored files are not shown. A file in conflict stands there once, as `U` (`src/facts.rs:641-646`). A binary file has no line counts.

Settings that change what `git diff` prints, such as external programs and other prefixes, are turned off, so that the patch can be applied (`diff`, `src/facts.rs:625-630`).

`git diff` writes to the index that it reads, so it gets a copy in a temporary folder (`src/facts.rs:589-594`).

## The answer

`--json` gives `base`, `commits` (commit, subject) and `files` (path, status, added, deleted), and `patch` only with `--patch`. As text there are the commits, the files and the sum of lines in a frame, with the patch below it. In a pipe the patch comes unchanged, so it can be handed to `git apply` (`src/main.rs:512-516`).

## Decisions & Alternatives

| Decision | Chosen | Alternatives Considered | Rationale |
|----------|--------|------------------------|-----------|
| What is compared with the base | The files on disk | HEAD | [inferred] Work of an agent is often not committed yet |
| Untracked files | A second, temporary index | Listing names only | `git diff` leaves them out; in an index of their own they are new files (`src/facts.rs:603`) |
| Index | A copy | The worktree's own | `git diff` writes to the index it reads, also with `--no-optional-locks` (`src/facts.rs:589`) |
| Colours in the patch | Added plain, deleted dim | Green and red | Those mean finished and error (`src/main.rs:488`) |

## Open Questions & Future Decisions

### Deferred
1. The patch holds no binary files, so it is not whole when there are some. Check `diff` knows that ("a patch for reading"), but the output does not say it.
2. Ignored files are left out without a word, though they count as something that would be lost in `state`.
3. The patch goes through text conversion, so bytes that are not UTF-8 change (`src/facts.rs:621`). Such a patch would not apply. Read from the code, not tried.

## Relies on

- [inferred] The base is measured from the main that is decided there (`state` § Which branch is main, STATE-MAIN-001, STATE-MAIN-002). Pinned for an unknown main by `diff_shapes` in `check/facts.py`.
- [inferred] The worktree is found by exact name, branch, REPO/NAME or path (`list` § Naming a worktree, LIST-GO-003, LIST-GO-004). Pinned by `diff_shapes` in `check/facts.py`.
- [inferred] Nothing is written to the repository (`list` § Reading writes nothing, LIST-READ-001). Pinned by `diff` in `check/facts.py`.
- [inferred] Text is drawn in the shared frame, and plain in a pipe (`command-line` § The look, CLI-LOOK-001). Pinned by `look_plain` in `check/look.py`.

## References

- `src/facts.rs:542-661`, `src/main.rs:484-529`
- Checks: `diff`, `diff_shapes` in `check/facts.py`
- External: `git`
