---
parent: high-level-design
prefix: LAND
---

# Land

## Context and Design Philosophy

This is the part that merges the work of a worktree into main and clears the worktree away, in one command: `wtt land WORKTREE`.

The result is meant to be the very commit that `git merge --no-ff` would make, down to its hash (check `land_event`). Nothing is ever pushed. Until main moves, no file and no ref has changed, so a refusal or a conflict costs nothing.

The code is `src/mainline.rs:444-594`.

## What can land

`to_land` asks the state and the blockers, before the fetch and again after it, since the fetch can take long (`src/mainline.rs:456-459, 511-534`).

| State | What happens |
|---|---|
| `open` | it is merged |
| `merged` | main is brought up to date, and the worktree is only removed |
| `new`, but main has a merge of this commit under this branch name | the same as `merged` |
| `new`, `squashed`, `detached`, `unknown`, `main` | refused, with the reason |

Whatever would stop a plain removal stops a landing first, except for `commits`: those are what lands. There is no `--force`.

A worktree whose removal was cut off is put back in its place first (`src/mainline.rs:452-455`).

## The merge

`merge` works without touching a checkout until its last step (`src/mainline.rs:547-585`):

1. `git merge-tree` merges the branch with the main that is ahead, local or origin's. A conflict ends it here and names the files.
2. `git commit-tree` makes the commit "Merge branch 'NAME'", signed if `commit.gpgSign` says so.
3. The repository is read again, and main fast-forwards to that commit. If somebody switched branches meanwhile, the merge does not end up on their branch.

The owner's merge drivers, rename settings and attributes count as in their own merge. Attributes are read from main and not from the folder that git starts in (`src/mainline.rs:552-555`).

The hooks `pre-merge-commit` and `commit-msg` do not run. When git would have run them, they are named in a remark (`src/mainline.rs:573-580`).

With diverged mains nothing lands. When origin cannot be reached, it goes on from the last known main and says so.

## After the merge

The worktree goes to the trash. If something comes in between, such as a program that starts in it, the exit code is 1 and the answer has both the `commit` and the `blockers`. A second run finds the state `merged` and only removes it (`src/mainline.rs:476-484`).

A landing that was killed anywhere is ended by running it again, with one merge commit and no more. If all commits of the branch came by cherry-pick, its reflog does not show that it has landed, so main is searched for the merge by its parents and message (`landed`, `src/mainline.rs:536-543`).

The text says how far main is ahead of origin, and that nothing is pushed.

## Decisions & Alternatives

| Decision | Chosen | Alternatives Considered | Rationale |
|----------|--------|------------------------|-----------|
| How to merge | `merge-tree`, `commit-tree`, fast-forward | `git merge --no-ff` in the checkout | Until main moves nothing has changed (`src/mainline.rs:545`), and plain git would overwrite ignored files even when told not to (check `land_in_the_way`) |
| Pushing | Never | Push after the merge | [inferred] A push cannot be taken back; the README promises that nothing is pushed |
| Merge drivers | The owner's | Turned off, as in the trial merges of `state` | As the owner's own merge would (`src/mainline.rs:552`) |
| Squashed branches | Refused, `wtt remove` is suggested | Removed like merged ones | [inferred] There is no merge to make |
| Hooks | Named, not run | Run them | [inferred] No checkout holds the merge when it is made |

## Open Questions & Future Decisions

### Deferred
1. Are the two hooks meant to stay unrun? A team that depends on `commit-msg` gets a remark only.
2. The hooks are found by `git hook list`. A git that does not have that command names none, in silence (`src/mainline.rs:576`).
3. The search for an earlier merge depends on the exact message "Merge branch 'NAME'".
4. After the fetch, Ctrl-C does not stop a landing by itself (MAIN-UPD-009).

## Relies on

- [inferred] Whether something has landed, is open or cannot land follows the states decided there (`state` § What finished means, STATE-FIN-002, STATE-FIN-007). Pinned by `land_states` in `check/mainline.py`.
- [inferred] What stops a landing are the reasons named there, without `commits` (`state` § What is in the way, STATE-WAY-001 to STATE-WAY-012). Pinned by `land_blocked` in `check/mainline.py`.
- [inferred] Origin is asked, and given up, as there (`mainline` § Fetching, MAIN-UPD-005, MAIN-UPD-008). Pinned by `land_origins` in `check/mainline.py`.
- [inferred] Main moves to the merge commit by the same fast-forward, with the same refusals (`mainline` § Moving main, MAIN-UPD-002, MAIN-UPD-003). Pinned by `land_in_the_way` and `land_main_elsewhere` in `check/mainline.py`.
- [inferred] The worktree goes to the trash and can come back, and an older removal that was cut off is put back (`trash` § Removing, TRASH-REM-001, TRASH-REM-005). Pinned by `land_event` and `land_killed` in `check/mainline.py`.
- [inferred] The old trash of the repository is purged at the end (`trash` § Purging, TRASH-PUR-001). Unpinned: the checks only see that the field is there.
- [inferred] The worktree is found by exact name, branch, REPO/NAME or path (`list` § Naming a worktree, LIST-GO-004). Pinned by `land_states` in `check/mainline.py`.
- [inferred] The answer is drawn in the shared frame and colours (`command-line` § The look, CLI-LOOK-003). Pinned by `land_text` in `check/mainline.py`.

## References

- `src/mainline.rs:444-594`
- Checks: `land_*` in `check/mainline.py`, `reftable` in `check/review.py`
- External: `git`, gpg through git
