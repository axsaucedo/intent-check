---
parent: high-level-design
prefix: TRASH
---

# Trash

## Context and Design Philosophy

This is the part that lets a person remove a worktree without fear: `wtt remove`, `wtt clean`, `wtt trash` and `wtt restore`. What goes away is kept for 14 days and comes back as it was, with its edits, ignored files, branch and reflogs.

Two rules shape the code (`src/effects.rs:1-4`):

- Every step looks before it acts, and leaves the worktree in its place or restorable. A job that was cut off anywhere can be run again.
- The lock with wtt's note comes first and goes last, because it keeps git from forgetting the worktree.

The four commands are one segment, because the note binds them: what a removal writes is what restore, trash and purge read. The code is `src/effects.rs`, with the `Note` in `src/git.rs:153-209` and the commands in `src/main.rs:531-769, 826-866`.

## The note

A worktree in the trash is still a worktree for git. It is locked, and the reason is `trash ` followed by a JSON note (`src/git.rs:153-209`): the ID, the old path, the branch, whether HEAD was on it, the commits, the time, whether the removal came to its end, and whether a purge has begun. There is no file of wtt's own that lists the trash.

- A worktree counts as in the trash if it has a note that can be read and lies directly in the folder `worktree-trash` of the git folder (`src/git.rs:425`). A lock with any other reason hides nothing.
- One with a note that lies elsewhere is a removal or restore that was cut off. It stays in the list, and its lock is not somebody else's: it does not stop a second run.
- The old path is kept relative to the repository, so a repository that was moved or copied restores into itself (`src/git.rs:187-189`). Older notes with an absolute path still work.
- The ID is the last part of the worktree's name, made safe, and the time in base 36 (`new_id`, `src/effects.rs:558`).

## Removing

`remove` runs under a lock on the git folder, so that one wtt at a time changes a repository. It waits up to 30 seconds for another (`alone`, `src/effects.rs:440`).

1. A half-done removal is put back first.
2. The worktree is locked with the note.
3. What is in the way is asked again.
4. The folder is renamed into the trash, in one step and never over anything.
5. Programs are looked for once more. If one came in, everything is put back.
6. git's two pointer files are set to the new place.
7. Commits that only private refs, a stopped operation or a detached HEAD's reflog hold get refs under `refs/wtt/ID/`, because `git gc` does not count those (`keep`, `src/effects.rs:487`).
8. HEAD lets go of the branch. The branch's reflog is copied, and the branch is deleted if it is still at the same commit and no other worktree has it. Otherwise it stays, and that is said.
9. The note says that it is done.

Three ways to call it differ in what stops them (`Mode`, `src/effects.rs:62-67`):

| Mode | Stopped by |
|---|---|
| `remove` | any blocker |
| `remove --force` | blockers that the trash cannot keep |
| `clean --yes` | any blocker, not being finished, and `recent` |

A repository with refs in the reftable format is refused, since a restore would not be exact (`src/effects.rs:97`).

## Cleaning up

`wtt clean` looks at the finished worktrees of every repository and changes nothing. It lists those that can go and those that are kept, with the reason. With `--yes` the first group goes to the trash (`src/main.rs:705-761`).

`recent` keeps a worktree whose HEAD moved in the last 24 hours, or for which that is not known (`src/effects.rs:104-120`).

## Restoring

`restore` takes an ID, REPO/ID, or that with the whole path, and also the old name, branch, REPO/NAME or path. When more than one matches, it lists the shortest forms that tell them apart (`src/main.rs:826-849`).

Folder, branch, reflog and HEAD are looked at each by itself, since a kill or a person may have left any of them undone (`put_back`, `src/effects.rs:253`). It overwrites nothing. It refuses, and says what to do, when:

- something is at the old path, or a folder above it cannot take it;
- the branch is at another commit, is checked out elsewhere, or its name clashes with another branch;
- a purge had begun, so the folder is not whole.

A HEAD that somebody has moved on since stays where it is, and that is said.

## Purging

The trash is emptied of what is older than 14 days at the end of each `remove`, `land` or `clean --yes`, in the repositories that it touched. There is no timer. `wtt trash --purge` does it in every repository, with `--days N` for another age, and 0 for everything (`src/effects.rs:369`).

What a program uses is not purged, nor anything when lsof gives no answer. The note is marked before the first file goes, so a purge that was cut off is ended by the next one and is never handed back as whole. Links are not followed, a disk mounted inside stops it, and nothing outside of the trash folder is touched (`delete`, `src/effects.rs:387`).

`wtt trash` lists what is there with its size on disk.

## Decisions & Alternatives

| Decision | Chosen | Alternatives Considered | Rationale |
|----------|--------|------------------------|-----------|
| Where the trash knows its contents | The lock reason of each worktree | A file of its own | The reason holds all that a restore needs (`src/git.rs:153`), and the lock keeps git from forgetting the worktree |
| Place of the trash | In the git folder | The system's trash | [inferred] It is on the same disk, so a rename moves it in one step, and it goes along when the repository moves |
| Moving | Exclusive rename | `rename(2)`, a copy | It never replaces an empty folder (`src/effects.rs:537`) |
| Telling git the new place | Writing the two files | `git worktree repair` | repair also writes into other folders, and one may belong to another repository (`src/effects.rs:457-458`) |
| Holding commits | Ordinary refs under `refs/wtt/` | Private refs | `git gc` does not count the private refs of a linked worktree (`src/effects.rs:487-488`) |
| When the purge runs | At the end of a removal | A timer or daemon | [inferred] No background process is needed |
| `clean` without `--yes` | Only shows | Removes at once | [inferred] It reaches into every repository |
| The last day | `recent` keeps it | Goes when finished | It may be that of an agent between two steps (`check/screen.py:562`) |
| Reftable repositories | Refused | Handled in part | From there a restore would not be exact (`src/effects.rs:97`) |

## Open Questions & Future Decisions

### Deferred
1. `clean` and `trash --purge` work on all repositories and take no `--repo`. Is that meant?
2. The README says that a removed worktree is deleted "after 14 days" by the next removal in that repository. Without one, or a purge by hand, it stays for good. Only the size in `wtt trash` tells.
3. `trash --purge` reads all repositories twice, so one that git cannot read is named twice on stderr (`src/main.rs:629-639`). Read from the code, not tried.
4. `effects.rs` calls the helpers `run` and `tell` of `mainline.rs` (`src/effects.rs:26, 516`). They are internals of `mainline`, not something its design promises.
5. Trash written by older versions is still supported (`KEPT`, absolute paths). Nothing says until when.
6. ADR-001, which the code names as the source of these rules, is not in this repository.

## Relies on

- [inferred] What stops a removal, and what `--force` may pass, is judged there (`state` § What is in the way, STATE-WAY-001 to STATE-WAY-012). Pinned by `blockers` in `check/effects.py`.
- [inferred] `clean` takes only what counts as finished there (`state` § What finished means, STATE-FIN-001). Pinned by `clean` in `check/effects.py`.
- [inferred] Programs that come in at the last moment, or sit in the trash, are found as there (`state` § Who is in it, STATE-BUSY-001, STATE-BUSY-003). Pinned by `program_inside` and `purge_in_use` in `check/effects.py`.
- [inferred] A worktree is named by exact name, branch, REPO/NAME or path (`list` § Naming a worktree, LIST-GO-004). Pinned by `forms` in `check/effects.py`.
- [inferred] `clean` and `trash` cover the repositories that the search finds (`list` § Finding repositories, LIST-FIND-001). Pinned by `clean` in `check/effects.py`.
- [inferred] Refusals and results are drawn in the shared look (`command-line` § The look, CLI-LOOK-002). Pinned by `look_effects` in `check/effects.py`.

## References

- `src/effects.rs`, `src/git.rs:153-209, 472-486`, `src/main.rs:531-769, 826-866`
- Checks: `check/effects.py`, `check/review.py`
- External: `git`, `lsof`, `renamex_np` on a Mac
